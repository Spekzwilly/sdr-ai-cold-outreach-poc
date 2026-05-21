import asyncio
import json
import os

import pandas as pd
import streamlit as st
from dotenv import load_dotenv

from ingestion import load_materials, load_sample_leads
from pipeline import STYLE_DEFAULTS, run_pipeline

load_dotenv()

st.set_page_config(page_title="SDR Cold Outreach PoC", layout="wide")


# ── session state ────────────────────────────────────────────────────────────

def _init_state():
    defaults = {
        "leads": [],
        "materials": [],
        "results": {},
        "approved": set(),
        "selected_lead": None,
        "drafts": {},
        "ingestion_warnings": [],
    }
    for k, v in defaults.items():
        if k not in st.session_state:
            st.session_state[k] = v


# ── generation ───────────────────────────────────────────────────────────────

def _run_generation(anthropic_key: str, style: dict):
    leads = st.session_state.leads
    materials = st.session_state.materials
    total = len(leads)

    st.session_state.results = {}
    st.session_state.approved = set()
    st.session_state.drafts = {}
    st.session_state.selected_lead = None

    progress_bar = st.sidebar.progress(0.0)
    status_text = st.sidebar.empty()
    calls = [0]

    def on_result(result: dict):
        calls[0] += 1
        lead_id = result["lead_id"]
        st.session_state.results[lead_id] = result
        if result.get("status") == "pending" and result.get("draft"):
            st.session_state.drafts[lead_id] = result["draft"]
        frac = min(calls[0] / (total * 2), 1.0)
        progress_bar.progress(frac)
        phase = "matching" if result.get("status") == "drafting" else "drafting"
        status_text.text(f"Processing… {phase} leads ({calls[0]}/{total * 2})")

    with st.sidebar:
        with st.spinner("Generating outreach…"):
            asyncio.run(
                run_pipeline(leads, materials, style, anthropic_key, on_result)
            )
    status_text.text(f"✅ Done — {total} leads processed")
    st.rerun()


# ── sidebar ──────────────────────────────────────────────────────────────────

def _render_sidebar():
    with st.sidebar:
        st.title("SDR Cold Outreach")

        # 0. API keys
        st.header("0 · API Keys")
        st.session_state.anthropic_key = st.text_input(
            "Anthropic API Key",
            value=st.session_state.get("anthropic_key", os.environ.get("ANTHROPIC_API_KEY", "")),
            type="password",
            placeholder="sk-ant-...",
        )
        # 1. Leads upload (simulated — always loads sample_leads.xml)
        st.header("1 · Leads")
        if st.button("Load Sample Leads", use_container_width=True):
            try:
                leads, warnings = load_sample_leads()
                st.session_state.leads = leads
                st.session_state.ingestion_warnings = warnings
                if leads:
                    st.success(f"{len(leads)} leads loaded")
            except ValueError as e:
                st.error(str(e))
                st.session_state.leads = []
                st.session_state.ingestion_warnings = []
        if st.session_state.leads:
            st.caption(f"{len(st.session_state.leads)} leads ready")
        for w in st.session_state.ingestion_warnings:
            st.warning(w)

        # 2. Writing Style
        st.header("2 · Writing Style")
        tone = st.radio("Tone", ["Professional", "Friendly", "Direct"], horizontal=True)
        length = st.radio("Length", ["Short", "Medium", "Long"], index=1, horizontal=True)
        hook = st.radio(
            "Hook", ["Question", "Observation", "Compliment"], index=1, horizontal=True
        )

        # 3. Generate
        st.header("3 · Generate")
        can_generate = bool(
            st.session_state.leads
            and st.session_state.materials
            and st.session_state.get("anthropic_key")
        )
        if not can_generate:
            if not st.session_state.get("anthropic_key"):
                st.caption("Enter your Anthropic API key to enable.")
            elif not st.session_state.leads:
                st.caption("Upload a leads file to enable.")
            else:
                st.caption("Materials catalog not loaded.")
        if st.button(
            "Generate Outreach",
            disabled=not can_generate,
            type="primary",
            use_container_width=True,
        ):
            _run_generation(
                st.session_state.anthropic_key.strip(),
                {"tone": tone, "length": length, "hook": hook},
            )


# ── results table ────────────────────────────────────────────────────────────

def _render_table(channel_leads: list, results: dict, channel: str):
    if not channel_leads:
        st.info("No leads for this channel")
        return

    rows = []
    for lead in channel_leads:
        r = results.get(lead["id"], {})
        is_approved = lead["id"] in st.session_state.approved
        status_val = r.get("status")
        if status_val == "error":
            error_detail = r.get("error", "")
            status = f"Error: {error_detail[:120]}" if error_detail else "Error"
        elif is_approved:
            status = "✅ Approved"
        elif status_val == "pending":
            status = "Ready"
        elif status_val == "drafting":
            status = "Drafting…"
        else:
            status = "Matching…"

        draft = r.get("draft", "")
        preview = (draft[:80] + "…") if len(draft) > 80 else draft or "—"

        rows.append(
            {
                "Lead Name": lead["name"],
                "Company": lead["company"],
                "Category": lead["industry"],
                "Matched Material": r.get("matched_material") or "—",
                "Draft Preview": preview,
                "Status": status,
                "_id": lead["id"],
                "_error": status_val == "error",
            }
        )

    df = pd.DataFrame(rows)
    display_df = df[["Lead Name", "Company", "Category", "Matched Material", "Draft Preview", "Status"]]

    event = st.dataframe(
        display_df,
        use_container_width=True,
        hide_index=True,
        selection_mode="single-row",
        on_select="rerun",
        key=f"table_{channel}",
    )

    if event.selection.rows:
        idx = event.selection.rows[0]
        row = rows[idx]
        if not row["_error"]:
            st.session_state.selected_lead = row["_id"]


# ── side drawer ───────────────────────────────────────────────────────────────

def _render_linkedin_actions(lead: dict, draft: str):
    st.markdown("---")
    c1, c2 = st.columns(2)
    with c1:
        escaped = json.dumps(draft)
        st.components.v1.html(
            f"""
            <style>
            .cp{{background:#ff4b4b;color:#fff;border:none;border-radius:8px;
                 padding:9px 14px;cursor:pointer;font-size:14px;width:100%;font-family:sans-serif;}}
            .cp:hover{{background:#d93f3f;}}
            </style>
            <button class="cp" onclick="navigator.clipboard.writeText({escaped}).then(()=>{{
                this.textContent='Copied!';
                setTimeout(()=>this.textContent='Copy Message',2000);
            }})">Copy Message</button>
            """,
            height=46,
        )
    with c2:
        contact = lead.get("contact", "")
        if "linkedin.com" in contact:
            st.link_button("Open LinkedIn →", url=contact, use_container_width=True)
        else:
            st.button(
                "Open LinkedIn",
                disabled=True,
                help="No LinkedIn URL provided for this lead",
                key=f"open_li_{lead['id']}",
                use_container_width=True,
            )


def _render_email_actions(lead: dict, draft: str, sendgrid_key: str):
    st.markdown("---")
    if not sendgrid_key:
        st.button(
            "Send Email",
            disabled=True,
            help="Configure SENDGRID_API_KEY to enable email sending",
            key=f"send_{lead['id']}",
            use_container_width=True,
        )
        return

    if st.button("Send Email", key=f"send_{lead['id']}", use_container_width=True, type="primary"):
        try:
            import sendgrid as sg_lib
            from sendgrid.helpers.mail import Mail

            lines = draft.split("\n")
            subject, body = "Hello", draft
            if lines and lines[0].lower().startswith("subject:"):
                subject = lines[0].split(":", 1)[1].strip()
                body = "\n".join(lines[1:]).strip()

            sg = sg_lib.SendGridAPIClient(api_key=sendgrid_key)
            mail = Mail(
                from_email="noreply@sdr-poc.com",
                to_emails=lead["contact"],
                subject=subject,
                plain_text_content=body,
            )
            sg.send(mail)
            st.success(f"Email sent to {lead['contact']}")
        except Exception as e:
            st.error(f"Send failed: {e}")


@st.dialog("Lead Details", width="large")
def _render_drawer(lead_map: dict, results: dict, sendgrid_key: str):
    sel_id = st.session_state.get("selected_lead")
    if not sel_id or sel_id not in results:
        return

    lead = lead_map[sel_id]
    result = results[sel_id]
    is_approved = sel_id in st.session_state.approved
    current_draft = st.session_state.drafts.get(sel_id, result.get("draft", ""))

    st.markdown(f"### {lead['name']} · {lead['company']}")
    st.caption(f"{lead['channel'].capitalize()} · {lead['contact']}")
    st.markdown(f"**Matched:** `{result.get('matched_material') or '—'}`")

    with st.expander("Why this material?", expanded=True):
        st.write(result.get("reasoning") or "—")

    edited = st.text_area(
        "Draft (editable)",
        value=current_draft,
        height=220,
        key=f"draft_area_{sel_id}",
    )
    st.session_state.drafts[sel_id] = edited

    c1, c2 = st.columns(2)
    with c1:
        label = "Approved ✅" if is_approved else "Approve"
        if st.button(label, key=f"approve_{sel_id}", type="primary", use_container_width=True):
            st.session_state.approved.add(sel_id)
            st.rerun()
    with c2:
        if st.button("Discard", key=f"discard_{sel_id}", use_container_width=True):
            st.session_state.drafts[sel_id] = result.get("draft", "")
            st.session_state.approved.discard(sel_id)
            # Ensure status returns to Ready
            if sel_id in st.session_state.results:
                st.session_state.results[sel_id]["status"] = "pending"
            st.rerun()

    if lead["channel"] == "linkedin":
        _render_linkedin_actions(lead, edited)
    else:
        _render_email_actions(lead, edited, sendgrid_key)

    st.markdown("---")
    if st.button("Close", key=f"close_drawer_{sel_id}", use_container_width=True):
        st.session_state.selected_lead = None
        st.rerun()


# ── main ─────────────────────────────────────────────────────────────────────

def main():
    _init_state()

    # Load materials catalog at startup
    if not st.session_state.materials:
        try:
            st.session_state.materials = load_materials()
        except ValueError as e:
            st.session_state.materials = []
            st.session_state["_materials_error"] = str(e)

    _render_sidebar()

    anthropic_key = st.session_state.get("anthropic_key", "")
    sendgrid_key = os.environ.get("SENDGRID_API_KEY", "")
    results = st.session_state.results
    leads = st.session_state.leads

    if st.session_state.get("_materials_error"):
        st.error(f"⚠️ Materials catalog error: {st.session_state['_materials_error']}")
        st.stop()

    if not results:
        st.title("SDR Cold Outreach PoC")
        if not anthropic_key:
            st.warning(
                "Paste your **Anthropic API Key** in the sidebar to get started."
            )
        else:
            st.markdown(
                "Upload your **leads XML** in the sidebar, configure writing style, "
                "then click **Generate Outreach**."
            )
            st.markdown("Need a test file? Click the uploader — it loads `sample_leads.xml` automatically.")
        return

    lead_map = {l["id"]: l for l in leads}
    email_leads = [l for l in leads if l["channel"] == "email" and l["id"] in results]
    linkedin_leads = [l for l in leads if l["channel"] == "linkedin" and l["id"] in results]

    tab_email, tab_linkedin = st.tabs(
        [f"Email ({len(email_leads)})", f"LinkedIn ({len(linkedin_leads)})"]
    )
    with tab_email:
        _render_table(email_leads, results, "email")
    with tab_linkedin:
        _render_table(linkedin_leads, results, "linkedin")

    if st.session_state.get("selected_lead"):
        _render_drawer(lead_map, results, sendgrid_key)


if __name__ == "__main__":
    main()
