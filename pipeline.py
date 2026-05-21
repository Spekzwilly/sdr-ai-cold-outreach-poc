import asyncio
import json
import os
import re
from typing import Callable

import anthropic

DEFAULT_MODEL = os.environ.get("ANTHROPIC_MODEL", "claude-sonnet-4-6")
MODEL_FALLBACKS = (
    "claude-sonnet-4-5-20250929",
    "claude-3-5-sonnet-20241022",
)
WEB_SEARCH_TOOL = {
    "type": "web_search_20250305",
    "name": "web_search",
    "max_uses": 3,
}

STYLE_DEFAULTS = {"tone": "Professional", "length": "Medium", "hook": "Observation"}

_LENGTH_GUIDE = {
    "Short": "approximately 3 sentences",
    "Medium": "approximately 5 sentences",
    "Long": "approximately 8 sentences",
}
_HOOK_GUIDE = {
    "Question": "open with a thought-provoking question relevant to the lead's industry",
    "Observation": "open with a relevant industry or company observation",
    "Compliment": "open with a specific, genuine compliment about the company",
}


def _api_error_message(exc: Exception) -> str:
    if isinstance(exc, anthropic.APIStatusError):
        body = getattr(exc, "body", None)
        if isinstance(body, dict):
            err = body.get("error")
            if isinstance(err, dict) and err.get("message"):
                return str(err["message"])
    return str(exc)


def _is_model_error(exc: anthropic.BadRequestError) -> bool:
    msg = _api_error_message(exc).lower()
    return any(
        token in msg
        for token in ("model", "not_found", "does not exist", "invalid model")
    )


async def _messages_create(
    client: anthropic.AsyncAnthropic,
    *,
    max_tokens: int,
    messages: list[dict],
    system: str | None = None,
    tools: list[dict] | None = None,
) -> anthropic.types.Message:
    models = [DEFAULT_MODEL]
    for model in MODEL_FALLBACKS:
        if model not in models:
            models.append(model)

    last_exc: anthropic.BadRequestError | None = None
    for model in models:
        kwargs: dict = {"model": model, "max_tokens": max_tokens, "messages": messages}
        if system is not None:
            kwargs["system"] = system
        if tools is not None:
            kwargs["tools"] = tools
        try:
            return await client.messages.create(**kwargs)
        except anthropic.BadRequestError as e:
            if _is_model_error(e):
                last_exc = e
                continue
            raise
    if last_exc is not None:
        raise last_exc
    raise RuntimeError("No models configured for Anthropic API calls")


def _style_instruction(style: dict) -> str:
    tone = style.get("tone", STYLE_DEFAULTS["tone"])
    length = style.get("length", STYLE_DEFAULTS["length"])
    hook = style.get("hook", STYLE_DEFAULTS["hook"])
    return (
        f"Writing style: {tone} tone. "
        f"Length: {_LENGTH_GUIDE[length]}. "
        f"Hook: {_HOOK_GUIDE[hook]}."
    )


async def _research_company(company: str, client: anthropic.AsyncAnthropic) -> str:
    try:
        msg = await _messages_create(
            client,
            max_tokens=600,
            tools=[WEB_SEARCH_TOOL],
            messages=[
                {
                    "role": "user",
                    "content": (
                        f"Search for recent public information about the company '{company}'. "
                        f"Return a concise summary (≤400 tokens) covering: what the company does, "
                        f"any recent notable events or launches, and inferred priorities or pain "
                        f"points relevant to a sales rep. Be factual and specific."
                    ),
                }
            ],
        )
        text_parts = [block.text for block in msg.content if hasattr(block, "text")]
        return "\n".join(text_parts).strip()
    except Exception:
        return ""


async def _match_material(
    lead: dict,
    research: str,
    materials: list[dict],
    client: anthropic.AsyncAnthropic,
) -> dict:
    lead_profile = (
        f"Name: {lead['name']}\n"
        f"Company: {lead['company']}\n"
        f"Industry: {lead['industry']}\n"
        f"Channel: {lead['channel']}\n"
    )
    if research:
        lead_profile += f"\nCompany Research:\n{research}"

    materials_block = "\n\n".join(
        f"Subject: {m['subject']}\nSummary: {m['summary']}"
        for m in materials
    )

    user = (
        f"Lead profile:\n{lead_profile}\n\n"
        f"Available marketing materials (subject + summary only):\n{materials_block}\n\n"
        "Select the single best-fit marketing material for this lead. "
        f'Return JSON with exactly these fields: {{"lead_id": "{lead["id"]}", '
        '"matched_material": "<exact subject string>", '
        '"reasoning": "<2-4 sentence explanation of why this material fits this lead>"}}'
        " Respond with valid JSON only — no markdown fences, no extra keys."
    )

    msg = await _messages_create(
        client,
        max_tokens=800,
        system="You are an expert SDR strategist. Respond with valid JSON only.",
        messages=[{"role": "user", "content": user}],
    )

    raw = msg.content[0].text.strip()
    match = re.search(r'\{.*\}', raw, re.DOTALL)
    if not match:
        raise ValueError(f"No JSON object found in model response: {raw[:200]}")
    return json.loads(match.group())


async def _draft_message(
    lead: dict,
    research: str,
    matched_material: dict,
    style: dict,
    client: anthropic.AsyncAnthropic,
) -> str:
    channel = lead["channel"]
    channel_rule = (
        f"For email: include a 'Subject:' line on the first line, then the message body. "
        f"Include the material link ({matched_material['link']}) as a call-to-action."
        if channel == "email"
        else "For LinkedIn: write a single short message ≤300 characters with no subject line."
    )

    lead_profile = (
        f"Name: {lead['name']}\n"
        f"Company: {lead['company']}\n"
        f"Industry: {lead['industry']}\n"
        f"Channel: {channel}\n"
        f"Contact: {lead['contact']}\n"
    )
    if research:
        lead_profile += f"\nCompany Research:\n{research}"

    user = (
        f"Lead profile:\n{lead_profile}\n\n"
        f"Marketing material to reference:\n"
        f"Subject: {matched_material['subject']}\n"
        f"Content: {matched_material['content']}\n\n"
        "Write a personalized outreach message for this lead using the material above. "
        "Return only the message text — no JSON, no commentary."
    )

    msg = await _messages_create(
        client,
        max_tokens=800,
        system=(
            f"You are an expert SDR copywriter. {_style_instruction(style)} {channel_rule}"
        ),
        messages=[{"role": "user", "content": user}],
    )

    return msg.content[0].text.strip()


async def _process_lead(
    lead: dict,
    materials: list[dict],
    style: dict,
    client: anthropic.AsyncAnthropic,
    semaphore: asyncio.Semaphore,
    on_result: Callable[[dict], None],
) -> dict:
    async with semaphore:
        # Phase 1: research + match
        try:
            research = await _research_company(lead["company"], client)
            match = await _match_material(lead, research, materials, client)
            matched_subject = match.get("matched_material", "")
            reasoning = match.get("reasoning", "")
        except Exception as e:
            result = {
                "lead_id": lead["id"],
                "matched_material": "",
                "reasoning": "",
                "draft": "",
                "status": "error",
                "error": _api_error_message(e),
            }
            on_result(result)
            return result

        # Report match result immediately (status: drafting)
        match_result = {
            "lead_id": lead["id"],
            "matched_material": matched_subject,
            "reasoning": reasoning,
            "draft": "",
            "status": "drafting",
        }
        on_result(match_result)

        # Phase 2: draft
        try:
            matched_material = next(
                (m for m in materials if m["subject"] == matched_subject), None
            )
            if not matched_material:
                # Fallback: use first material if subject didn't match exactly
                matched_material = materials[0]
            draft = await _draft_message(lead, research, matched_material, style, client)
        except Exception as e:
            result = {
                "lead_id": lead["id"],
                "matched_material": matched_subject,
                "reasoning": reasoning,
                "draft": "",
                "status": "error",
                "error": _api_error_message(e),
            }
            on_result(result)
            return result

        result = {
            "lead_id": lead["id"],
            "matched_material": matched_subject,
            "reasoning": reasoning,
            "draft": draft,
            "status": "pending",
        }
        on_result(result)
        return result


async def run_pipeline(
    leads: list[dict],
    materials: list[dict],
    style: dict,
    anthropic_key: str,
    on_result: Callable[[dict], None],
) -> dict[str, dict]:
    client = anthropic.AsyncAnthropic(api_key=anthropic_key.strip())
    semaphore = asyncio.Semaphore(5)

    async def process_one(lead: dict) -> dict:
        return await _process_lead(lead, materials, style, client, semaphore, on_result)

    results_list = await asyncio.gather(*[process_one(l) for l in leads])
    return {r["lead_id"]: r for r in results_list}
