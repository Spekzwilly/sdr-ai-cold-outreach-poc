import json
import os
import xml.etree.ElementTree as ET

REQUIRED_FIELDS = ["name", "company", "industry", "channel", "contact"]
VALID_CHANNELS = {"email", "linkedin"}
MATERIAL_REQUIRED_FIELDS = ["subject", "link", "summary", "content"]


def parse_leads_xml(file_bytes: bytes) -> tuple[list[dict], list[str]]:
    warnings = []
    try:
        root = ET.fromstring(file_bytes)
    except ET.ParseError as e:
        raise ValueError(f"Invalid XML: {e}")

    raw_leads = root.findall("lead")
    valid_leads = []

    for i, el in enumerate(raw_leads, start=1):
        lead = {f: (el.findtext(f) or "").strip() for f in REQUIRED_FIELDS}
        lead["id"] = f"lead_{i}"

        missing = [f for f in REQUIRED_FIELDS if not lead[f]]
        if missing:
            label = lead.get("company") or f"Lead {i}"
            warnings.append(f"Lead {i} ({label}) missing: {', '.join(missing)} — skipped")
            continue

        if lead["channel"] not in VALID_CHANNELS:
            warnings.append(
                f"Lead {i} ({lead['company']}) invalid channel '{lead['channel']}' — skipped"
            )
            continue

        valid_leads.append(lead)

    if len(valid_leads) > 20:
        warnings.append("Only the first 20 leads will be processed in this PoC run")
        valid_leads = valid_leads[:20]

    return valid_leads, warnings


def load_materials(path: str = "materials.json") -> list[dict]:
    if not os.path.exists(path):
        raise ValueError(f"materials.json not found at '{path}' — add it to the project root")
    try:
        with open(path, encoding="utf-8") as f:
            data = json.load(f)
    except json.JSONDecodeError as e:
        raise ValueError(f"materials.json is not valid JSON: {e}")
    if not isinstance(data, list):
        raise ValueError("materials.json must be a JSON array")
    for i, entry in enumerate(data):
        missing = [field for field in MATERIAL_REQUIRED_FIELDS if not isinstance(entry.get(field), str)]
        if missing:
            raise ValueError(f"materials.json entry {i} is missing required field(s): {', '.join(missing)}")
    return data


def load_sample_leads() -> tuple[list[dict], list[str]]:
    xml_path = "sample_leads.xml"
    if not os.path.exists(xml_path):
        raise ValueError(f"sample_leads.xml not found at '{xml_path}'")
    with open(xml_path, "rb") as f:
        return parse_leads_xml(f.read())
