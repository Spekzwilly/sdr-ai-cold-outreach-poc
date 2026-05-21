"""
Tests for pipeline.py — focused on verifying that "Matched Material" and
"Draft Preview" columns are populated after run_pipeline completes.

Runs without a real API key by mocking the Anthropic client.
"""
import asyncio
import json
import re
import pytest
from unittest.mock import AsyncMock, MagicMock, patch

import anthropic.types as at
from pipeline import (
    _match_material,
    _research_company,
    _draft_message,
    _process_lead,
    run_pipeline,
    STYLE_DEFAULTS,
)

# ── fixtures ──────────────────────────────────────────────────────────────────

SAMPLE_LEAD = {
    "id": "lead_1",
    "name": "Sarah Chen",
    "company": "Shopify",
    "industry": "E-commerce",
    "channel": "email",
    "contact": "sarah.chen@shopify.com",
}

SAMPLE_MATERIALS = [
    {
        "subject": "INNISFREE — Omnichannel CDP & Personalization",
        "link": "https://www.appier.com/innisfree",
        "summary": "Best for: beauty/cosmetics brands. Drove +23% purchase conversion.",
        "content": "INNISFREE deployed AIRIS + AIQUA + BotBonnie and saw +23% conversion.",
    },
    {
        "subject": "DK Shoes — AI-Powered Merchandising",
        "link": "https://www.appier.com/dk-shoes",
        "summary": "Best for: retail brands. +28% AOV, 14x faster merchandising.",
        "content": "DK Shoes used AIRIS + AIQUA + Audience Agent for 14x faster analysis.",
    },
]

MATCH_JSON = {
    "lead_id": "lead_1",
    "matched_material": "INNISFREE — Omnichannel CDP & Personalization",
    "reasoning": "Good fit for e-commerce because of omnichannel CDP capabilities.",
}

DRAFT_TEXT = "Subject: Boost Shopify conversions with AI\n\nHi Sarah, ..."


def _make_text_msg(text: str) -> at.Message:
    """Build a minimal Message object with a single TextBlock."""
    return at.Message(
        id="msg_test",
        content=[at.TextBlock(type="text", text=text)],
        model="claude-sonnet-4-6",
        role="assistant",
        stop_reason="end_turn",
        stop_sequence=None,
        type="message",
        usage=at.Usage(input_tokens=10, output_tokens=20),
    )


def _make_async_client(match_response: str, draft_response: str, research_response: str = "") -> MagicMock:
    """
    Build a mock AsyncAnthropic client.

    Call order in _process_lead per lead:
      1. _research_company  → research_response
      2. _match_material    → match_response
      3. _draft_message     → draft_response
    """
    client = MagicMock()

    async def create_side_effect(**kwargs):
        # Distinguish calls by presence of 'tools' kwarg (research) vs system prompt content
        tools = kwargs.get("tools")
        system = kwargs.get("system", "")
        if tools:
            # _research_company call
            return _make_text_msg(research_response)
        elif "SDR strategist" in system:
            # _match_material call
            return _make_text_msg(match_response)
        else:
            # _draft_message call
            return _make_text_msg(draft_response)

    client.messages.create = AsyncMock(side_effect=create_side_effect)
    return client


# ── Phase 1: _match_material JSON parsing ─────────────────────────────────────

class TestMatchMaterialParsing:
    """Validate that _match_material correctly extracts matched_material from
    various API response formats."""

    def _run(self, raw_text: str) -> dict:
        client = MagicMock()
        client.messages.create = AsyncMock(return_value=_make_text_msg(raw_text))
        return asyncio.run(_match_material(SAMPLE_LEAD, "", SAMPLE_MATERIALS, client))

    def test_plain_json(self):
        """API returns bare JSON — most common case."""
        result = self._run(json.dumps(MATCH_JSON))
        assert result["matched_material"] == MATCH_JSON["matched_material"]
        assert result["reasoning"] == MATCH_JSON["reasoning"]

    def test_json_in_markdown_fence(self):
        """API wraps JSON in ```json ... ``` — regex must still extract it."""
        fenced = f"```json\n{json.dumps(MATCH_JSON)}\n```"
        result = self._run(fenced)
        assert result["matched_material"] == MATCH_JSON["matched_material"]

    def test_json_with_leading_prose(self):
        """API adds explanation before JSON — regex must find the object."""
        prose = f"Here is the best match:\n\n{json.dumps(MATCH_JSON)}"
        result = self._run(prose)
        assert result["matched_material"] == MATCH_JSON["matched_material"]

    def test_matched_material_is_non_empty(self):
        """Core assertion: matched_material must not be empty string."""
        result = self._run(json.dumps(MATCH_JSON))
        assert result.get("matched_material"), (
            f"matched_material is empty or missing; full result: {result}"
        )

    def test_missing_json_raises(self):
        """If API returns prose with no JSON object, ValueError is raised."""
        with pytest.raises((ValueError, json.JSONDecodeError)):
            self._run("Sorry, I cannot select a material right now.")


# ── Phase 2: _process_lead on_result data flow ────────────────────────────────

class TestProcessLeadDataFlow:
    """Verify that on_result receives results with matched_material and draft
    populated — these map to the 'Matched Material' and 'Draft Preview'
    columns in the UI table."""

    def _run_lead(self, match_json: dict, draft: str, research: str = ""):
        client = _make_async_client(
            match_response=json.dumps(match_json),
            draft_response=draft,
            research_response=research,
        )
        collected = []
        semaphore = asyncio.Semaphore(5)
        asyncio.run(
            _process_lead(
                SAMPLE_LEAD,
                SAMPLE_MATERIALS,
                STYLE_DEFAULTS,
                client,
                semaphore,
                collected.append,
            )
        )
        return collected

    def test_two_on_result_calls_per_lead(self):
        """on_result must be called exactly twice: once after matching, once after drafting."""
        calls = self._run_lead(MATCH_JSON, DRAFT_TEXT)
        assert len(calls) == 2, f"Expected 2 on_result calls, got {len(calls)}"

    def test_first_call_has_matched_material(self):
        """First call (status=drafting) must already carry matched_material."""
        calls = self._run_lead(MATCH_JSON, DRAFT_TEXT)
        first = calls[0]
        assert first["status"] == "drafting"
        assert first["matched_material"] == MATCH_JSON["matched_material"], (
            f"First on_result missing matched_material: {first}"
        )

    def test_final_call_has_both_fields(self):
        """Final call (status=pending) must have matched_material AND draft."""
        calls = self._run_lead(MATCH_JSON, DRAFT_TEXT)
        final = calls[-1]
        assert final["status"] == "pending"
        assert final["matched_material"] == MATCH_JSON["matched_material"], (
            f"Final result missing matched_material: {final}"
        )
        assert final["draft"] == DRAFT_TEXT, (
            f"Final result missing draft: {final}"
        )

    def test_research_failure_does_not_block_data(self):
        """Even when research API fails (returns ''), matching still succeeds."""
        # Simulate _research_company raising an exception → it internally catches → ""
        client = MagicMock()
        call_order = []

        async def create_side_effect(**kwargs):
            tools = kwargs.get("tools")
            system = kwargs.get("system", "")
            if tools:
                call_order.append("research")
                raise Exception("web_search API unavailable")
            elif "SDR strategist" in system:
                call_order.append("match")
                return _make_text_msg(json.dumps(MATCH_JSON))
            else:
                call_order.append("draft")
                return _make_text_msg(DRAFT_TEXT)

        client.messages.create = AsyncMock(side_effect=create_side_effect)
        collected = []
        semaphore = asyncio.Semaphore(5)
        asyncio.run(
            _process_lead(
                SAMPLE_LEAD,
                SAMPLE_MATERIALS,
                STYLE_DEFAULTS,
                client,
                semaphore,
                collected.append,
            )
        )
        assert "match" in call_order, "match phase should still run when research fails"
        final = collected[-1]
        assert final["status"] == "pending", f"Expected pending status, got: {final['status']}"
        assert final["matched_material"] == MATCH_JSON["matched_material"]

    def test_match_api_failure_sets_error_status(self):
        """When _match_material raises an exception, status=error and on_result
        is called once with empty matched_material."""
        client = MagicMock()

        async def create_side_effect(**kwargs):
            tools = kwargs.get("tools")
            system = kwargs.get("system", "")
            if tools:
                return _make_text_msg("")
            elif "SDR strategist" in system:
                raise Exception("match API failed")
            else:
                return _make_text_msg(DRAFT_TEXT)

        client.messages.create = AsyncMock(side_effect=create_side_effect)
        collected = []
        semaphore = asyncio.Semaphore(5)
        asyncio.run(
            _process_lead(
                SAMPLE_LEAD,
                SAMPLE_MATERIALS,
                STYLE_DEFAULTS,
                client,
                semaphore,
                collected.append,
            )
        )
        assert len(collected) == 1
        assert collected[0]["status"] == "error"
        assert collected[0]["matched_material"] == ""

    def test_error_message_is_captured_not_lost(self):
        """The actual API error message must be stored in result['error'] so the
        UI can surface it. This test ensures the error is not silently discarded."""
        client = MagicMock()
        api_error_msg = "AuthenticationError: invalid x-api-key"

        async def create_side_effect(**kwargs):
            system = kwargs.get("system", "")
            tools = kwargs.get("tools")
            if tools:
                return _make_text_msg("")
            elif "SDR strategist" in system:
                raise Exception(api_error_msg)
            return _make_text_msg(DRAFT_TEXT)

        client.messages.create = AsyncMock(side_effect=create_side_effect)
        collected = []
        semaphore = asyncio.Semaphore(5)
        asyncio.run(
            _process_lead(
                SAMPLE_LEAD,
                SAMPLE_MATERIALS,
                STYLE_DEFAULTS,
                client,
                semaphore,
                collected.append,
            )
        )
        result = collected[0]
        assert "error" in result, "result must contain 'error' key"
        assert result["error"], "error message must be non-empty"
        assert api_error_msg in result["error"], (
            f"Expected error message to contain '{api_error_msg}', got: {result['error']!r}"
        )

    def test_table_row_shows_error_reason(self):
        """Simulate _render_table logic: when status=error the 'Status' column
        must carry enough info to diagnose — not just the string 'Error'."""
        error_result = {
            "lead_id": "lead_1",
            "matched_material": "",
            "reasoning": "",
            "draft": "",
            "status": "error",
            "error": "AuthenticationError: invalid x-api-key",
        }
        # Mimic app.py _render_table status computation
        status_val = error_result.get("status")
        is_approved = False
        if status_val == "error":
            error_detail = error_result.get("error", "")
            status = f"Error: {error_detail[:60]}" if error_detail else "Error"
        elif is_approved:
            status = "✅ Approved"
        elif status_val == "pending":
            status = "Ready"
        elif status_val == "drafting":
            status = "Drafting…"
        else:
            status = "Matching…"

        assert status != "Error", (
            "Status column shows bare 'Error' with no detail — the API error is invisible to the user. "
            f"Got: {status!r}. The table should show the error reason so the user can diagnose."
        )


# ── Phase 3: run_pipeline end-to-end ──────────────────────────────────────────

class TestRunPipelineEndToEnd:
    """Simulate what the Streamlit app does: run the pipeline, collect results
    in a dict keyed by lead_id, then check the table columns."""

    LEADS = [
        {
            "id": "lead_1",
            "name": "Sarah Chen",
            "company": "Shopify",
            "industry": "E-commerce",
            "channel": "email",
            "contact": "sarah.chen@shopify.com",
        },
        {
            "id": "lead_2",
            "name": "Marcus Johnson",
            "company": "Stripe",
            "industry": "Fintech",
            "channel": "linkedin",
            "contact": "https://linkedin.com/in/marcusjohnson",
        },
    ]

    def _run_pipeline(self) -> dict[str, dict]:
        client = _make_async_client(
            match_response=json.dumps(MATCH_JSON),
            draft_response=DRAFT_TEXT,
        )
        results: dict[str, dict] = {}

        def on_result(result: dict):
            results[result["lead_id"]] = result

        with patch("pipeline.anthropic.AsyncAnthropic", return_value=client):
            asyncio.run(
                run_pipeline(
                    self.LEADS,
                    SAMPLE_MATERIALS,
                    STYLE_DEFAULTS,
                    "sk-ant-fake",
                    on_result,
                )
            )
        return results

    def test_all_leads_in_results(self):
        results = self._run_pipeline()
        for lead in self.LEADS:
            assert lead["id"] in results, f"lead {lead['id']} missing from results"

    def test_matched_material_column_not_empty(self):
        """'Matched Material' column must not show '—' (which happens when
        matched_material is empty/None)."""
        results = self._run_pipeline()
        for lead in self.LEADS:
            r = results.get(lead["id"], {})
            value = r.get("matched_material") or "—"
            assert value != "—", (
                f"lead {lead['id']}: matched_material is empty. Full result: {r}"
            )

    def test_draft_preview_column_not_empty(self):
        """'Draft Preview' column must not show '—' (which happens when draft is empty)."""
        results = self._run_pipeline()
        for lead in self.LEADS:
            r = results.get(lead["id"], {})
            draft = r.get("draft", "")
            preview = (draft[:80] + "…") if len(draft) > 80 else draft or "—"
            assert preview != "—", (
                f"lead {lead['id']}: draft is empty. Full result: {r}"
            )

    def test_status_is_pending_not_error(self):
        """All leads should reach 'pending' status, not 'error'."""
        results = self._run_pipeline()
        for lead in self.LEADS:
            r = results.get(lead["id"], {})
            assert r.get("status") == "pending", (
                f"lead {lead['id']}: unexpected status '{r.get('status')}'. "
                f"error: {r.get('error', 'none')}. Full result: {r}"
            )

    def test_lead_id_key_matches(self):
        """result['lead_id'] must match the key used to store it."""
        results = self._run_pipeline()
        for lead_id, result in results.items():
            assert result["lead_id"] == lead_id, (
                f"key mismatch: stored under '{lead_id}' but result['lead_id'] = '{result['lead_id']}'"
            )


# ── Phase 4: regex edge cases ─────────────────────────────────────────────────

class TestRegexParsing:
    """Unit-test the regex used in _match_material directly."""

    def _extract(self, raw: str):
        match = re.search(r'\{.*\}', raw, re.DOTALL)
        if not match:
            raise ValueError("No JSON found")
        return json.loads(match.group())

    def test_simple_json(self):
        data = {"matched_material": "INNISFREE", "lead_id": "lead_1", "reasoning": "fits"}
        assert self._extract(json.dumps(data)) == data

    def test_json_with_newlines_in_values(self):
        data = {"matched_material": "INNISFREE", "lead_id": "lead_1", "reasoning": "fits\nbecause of x\nand y"}
        result = self._extract(json.dumps(data))
        assert result["matched_material"] == "INNISFREE"

    def test_regex_handles_nested_braces_in_reasoning(self):
        """Reasoning that contains {} should not confuse the greedy regex."""
        raw = '{"lead_id": "lead_1", "matched_material": "DK Shoes", "reasoning": "Use {CDP} to unify data."}'
        result = self._extract(raw)
        assert result["matched_material"] == "DK Shoes"

    def test_regex_fails_on_no_json(self):
        with pytest.raises(ValueError):
            self._extract("I cannot determine the best material.")
