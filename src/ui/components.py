"""
EnergyBae -- Premium reusable Streamlit UI components (v3).
Uses inline styles on all layout-critical elements to guarantee rendering
regardless of Streamlit CSS specificity overrides on custom div classes.
Business logic fully preserved.
"""

from __future__ import annotations

import streamlit as st

from src.extraction.schema import BillData


# ── Style helpers ──────────────────────────────────────────────────────────────

# Glass card base style
_CARD = (
    'background:rgba(5,12,24,.82);'
    'backdrop-filter:blur(22px);'
    '-webkit-backdrop-filter:blur(22px);'
    'border:1px solid rgba(0,180,255,.10);'
    'border-radius:20px;'
    'padding:1.3rem 1.4rem;'
    'margin-bottom:.85rem;'
    'box-shadow:0 8px 44px rgba(0,0,0,.4),inset 0 1px 0 rgba(255,255,255,.05);'
    'transition:all .28s cubic-bezier(.4,0,.2,1);'
)

_CARD_HDR = (
    'display:flex;align-items:center;gap:11px;'
    'margin-bottom:.85rem;padding-bottom:.7rem;'
    'border-bottom:1px solid rgba(255,255,255,.045);'
)

_CARD_ICON = (
    'width:34px;height:34px;border-radius:9px;'
    'background:linear-gradient(135deg,rgba(0,200,255,.16),rgba(168,85,247,.16));'
    'display:flex;align-items:center;justify-content:center;'
    'font-size:16px;flex-shrink:0;'
)

_CARD_LABEL = (
    'font-size:.72rem;font-weight:700;color:#8892B0;'
    'letter-spacing:.09em;text-transform:uppercase;'
)

_FIELD_ROW = (
    'display:flex;justify-content:space-between;align-items:center;'
    'padding:.5rem 0;border-bottom:1px solid rgba(255,255,255,.035);gap:.7rem;'
)

_FIELD_VAL_WRAP = 'display:flex;align-items:center;gap:6px;justify-content:flex-end;'


# ── Score helpers ──────────────────────────────────────────────────────────────

def _conf_color(score: float) -> str:
    if score >= 0.85:
        return "#00E676"
    if score >= 0.65:
        return "#FFAA00"
    return "#FF4D6D"


def _chip(score: float) -> str:
    if score == 0.0:
        return ""
    if score >= 0.85:
        bg, col, bd = "rgba(0,230,118,.1)", "#00E676", "rgba(0,230,118,.24)"
    elif score >= 0.65:
        bg, col, bd = "rgba(255,170,0,.1)", "#FFAA00", "rgba(255,170,0,.24)"
    else:
        bg, col, bd = "rgba(255,77,109,.1)", "#FF4D6D", "rgba(255,77,109,.24)"
    return (
        f'<span style="display:inline-flex;align-items:center;gap:3px;'
        f'padding:2px 7px;border-radius:6px;font-size:.64rem;font-weight:700;'
        f'white-space:nowrap;flex-shrink:0;background:{bg};color:{col};border:1px solid {bd};">'
        f'&#11044; {score:.0%}</span>'
    )


# ── Public components ──────────────────────────────────────────────────────────

def render_header() -> None:
    """Hero section: solar icon, badge, gradient title, subtitle, workflow steps."""

    # Build each step's HTML with full inline styles
    def _step(num: str, icon: str, label: str, delay: int) -> str:
        return (
            f'<div style="display:flex;flex-direction:column;align-items:center;gap:5px;'
            f'padding:13px 16px;'
            f'background:rgba(255,255,255,.028);'
            f'border:1px solid rgba(0,200,255,.09);'
            f'border-radius:18px;min-width:100px;cursor:default;'
            f'animation:stepReveal .55s ease {delay}ms both;">'

            f'<div style="width:24px;height:24px;border-radius:50%;'
            f'background:linear-gradient(135deg,rgba(0,200,255,.2),rgba(168,85,247,.2));'
            f'border:1px solid rgba(0,200,255,.25);'
            f'display:flex;align-items:center;justify-content:center;'
            f'font-size:.63rem;font-weight:800;color:#00C8FF;">{num}</div>'

            f'<div style="font-size:1.3rem;line-height:1;margin:1px 0;">{icon}</div>'

            f'<div style="font-size:.64rem;font-weight:700;color:#8892B0;'
            f'text-transform:uppercase;letter-spacing:.07em;white-space:nowrap;">{label}</div>'

            f'</div>'
        )

    _arrow = (
        '<span style="font-size:.82rem;color:rgba(0,200,255,.25);'
        'padding:0 2px;flex-shrink:0;margin-bottom:16px;">&#8594;</span>'
    )

    st.html(
        # Hero wrapper
        '<div class="eb-hero" style="text-align:center;padding:2.2rem 1rem 1.6rem;'
        'animation:fadeInUp .65s ease both;">'

        # Solar icon circle
        '<div style="display:flex;align-items:center;justify-content:center;'
        'width:72px;height:72px;border-radius:50%;'
        'background:radial-gradient(circle,rgba(255,140,0,.16) 0%,rgba(0,200,255,.07) 60%,transparent 75%);'
        'border:1px solid rgba(255,140,0,.22);font-size:2rem;'
        'margin:0 auto 1.15rem auto;'
        'box-shadow:0 0 0 12px rgba(255,140,0,.03),0 0 0 24px rgba(255,140,0,.015),'
        '0 8px 32px rgba(0,0,0,.28);'
        'animation:floatY 5s ease-in-out infinite;">&#9728;</div>'

        # AI-Powered badge
        '<div style="display:inline-flex;align-items:center;gap:7px;'
        'padding:6px 18px;background:rgba(0,200,255,.07);'
        'border:1px solid rgba(0,200,255,.2);border-radius:30px;'
        'font-size:.72rem;font-weight:700;color:#00C8FF;letter-spacing:.05em;'
        'margin-bottom:1.2rem;text-transform:uppercase;">'
        '<div style="width:5px;height:5px;border-radius:50%;background:#00C8FF;'
        'animation:pulseRing 2.4s ease-in-out infinite;display:inline-block;"></div>'
        'AI-Powered &nbsp;&bull;&nbsp; Solar Intelligence'
        '</div>'

        # Title (gradient via CSS, fallback to white)
        '<h1 class="eb-hero-title" style="'
        'font-family:\'Space Grotesk\',sans-serif;'
        'font-size:clamp(2rem,4.2vw,3.2rem);font-weight:900;line-height:1.06;'
        'letter-spacing:-.045em;margin-bottom:.85rem;'
        'background:linear-gradient(135deg,#FFFFFF 0%,#EEF4FF 15%,#00C8FF 45%,#A855F7 75%,#FFAA00 100%);'
        'background-size:280% 280%;'
        '-webkit-background-clip:text;-webkit-text-fill-color:transparent;'
        'background-clip:text;animation:solarDrift 10s ease-in-out infinite;">'
        'Smart Solar Load Calculator</h1>'

        # Subtitle
        '<p style="font-size:.93rem;color:#8892B0;max-width:440px;margin:0 auto 2rem auto;'
        'line-height:1.68;font-weight:400;">'
        'Upload your MSEDCL bill &mdash; AI extracts every field, validates the data, '
        'and populates your solar workbook instantly.'
        '</p>'

        # Workflow steps — inline flex container (critical for horizontal layout)
        '<div style="display:flex;flex-direction:row;align-items:center;'
        'justify-content:center;flex-wrap:nowrap;gap:0;'
        'max-width:820px;margin:0 auto;animation:fadeInUp .9s ease .35s both;">'
        + _step("01", "&#128228;", "Upload", 0)
        + _arrow
        + _step("02", "&#129302;", "AI Extract", 80)
        + _arrow
        + _step("03", "&#9989;", "Validate", 160)
        + _arrow
        + _step("04", "&#128202;", "Fill Excel", 240)
        + _arrow
        + _step("05", "&#11015;", "Download", 320)
        + '</div>'  # steps row

        '</div>'  # hero
    )


def render_upload_section() -> object:
    """Glass-card upload zone. Returns uploaded file or None."""
    st.html(
        f'<div style="{_CARD}">'
        f'<div style="{_CARD_HDR}">'
        f'<div style="{_CARD_ICON}">&#128228;</div>'
        f'<span style="{_CARD_LABEL}">Upload Bill</span>'
        '</div>'

        '<div style="border:2px dashed rgba(0,200,255,.18);border-radius:16px;'
        'padding:1.1rem;background:rgba(0,200,255,.018);margin-bottom:.7rem;">'

        '<div style="display:flex;align-items:center;gap:11px;margin-bottom:.5rem;">'
        '<div style="width:44px;height:44px;border-radius:11px;'
        'background:linear-gradient(135deg,rgba(0,200,255,.16),rgba(168,85,247,.13));'
        'display:flex;align-items:center;justify-content:center;font-size:20px;flex-shrink:0;">'
        '&#128196;</div>'
        '<div style="font-size:.94rem;font-weight:700;color:#F0F4FF;">Upload Electricity Bill</div>'
        '</div>'

        '<p style="font-size:.77rem;color:#8892B0;line-height:1.55;margin-bottom:.65rem;">'
        'Drag &amp; drop or click to select your MSEDCL Maharashtra electricity bill. '
        'Supports scanned images and PDF documents.'
        '</p>'

        '<div style="display:flex;gap:5px;flex-wrap:wrap;">'
        '<span style="padding:3px 9px;background:rgba(0,200,255,.07);'
        'border:1px solid rgba(0,200,255,.18);border-radius:7px;'
        'font-size:.65rem;font-weight:700;color:#00C8FF;letter-spacing:.06em;">PDF</span>'
        '<span style="padding:3px 9px;background:rgba(0,200,255,.07);'
        'border:1px solid rgba(0,200,255,.18);border-radius:7px;'
        'font-size:.65rem;font-weight:700;color:#00C8FF;letter-spacing:.06em;">JPEG</span>'
        '<span style="padding:3px 9px;background:rgba(0,200,255,.07);'
        'border:1px solid rgba(0,200,255,.18);border-radius:7px;'
        'font-size:.65rem;font-weight:700;color:#00C8FF;letter-spacing:.06em;">PNG</span>'
        '<span style="padding:3px 9px;background:rgba(0,200,255,.07);'
        'border:1px solid rgba(0,200,255,.18);border-radius:7px;'
        'font-size:.65rem;font-weight:700;color:#00C8FF;letter-spacing:.06em;">MSEDCL</span>'
        '</div>'
        '</div>'  # upload-wrap
    )

    uploaded = st.file_uploader(
        "Upload MSEDCL electricity bill",
        type=["jpg", "jpeg", "png", "pdf"],
        help="Supported formats: JPEG, PNG, PDF — MSEDCL Maharashtra format",
        label_visibility="collapsed",
    )

    st.html('</div>')
    return uploaded


def render_bill_preview(image_bytes: bytes) -> None:
    """Display uploaded bill in a premium glass preview frame."""
    st.html(
        '<div style="font-size:.66rem;font-weight:800;color:#4A5578;'
        'text-transform:uppercase;letter-spacing:.1em;margin:.8rem 0 .48rem 2px;">Bill Preview</div>'
        '<div style="border:1px solid rgba(0,180,255,.1);border-radius:16px;overflow:hidden;'
        'box-shadow:0 8px 36px rgba(0,0,0,.44),0 0 24px rgba(0,200,255,.06);'
        'background:#081626;">'
        '<div style="display:flex;align-items:center;gap:6px;padding:.42rem .65rem;'
        'border-bottom:1px solid rgba(255,255,255,.045);background:rgba(0,0,0,.35);">'
        '<div style="width:7px;height:7px;border-radius:50%;background:#ff5f56;"></div>'
        '<div style="width:7px;height:7px;border-radius:50%;background:#febc2e;margin-left:5px;"></div>'
        '<div style="width:7px;height:7px;border-radius:50%;background:#27c93f;margin-left:5px;"></div>'
        '<span style="font-size:.68rem;color:#4A5578;margin-left:9px;">Bill Preview</span>'
        '</div>'
    )
    st.image(image_bytes, caption="", use_container_width=True)
    st.html('</div>')


def render_consumer_selector() -> int:
    """Consumer slot selector (1 or 2)."""
    st.html(
        '<div style="font-size:.66rem;font-weight:800;color:#4A5578;'
        'text-transform:uppercase;letter-spacing:.1em;margin-bottom:.48rem;padding-left:2px;">'
        'Consumer Slot</div>'
    )
    choice = st.radio(
        "Populate Excel as:",
        options=["Consumer 1 (Column D)", "Consumer 2 (Column H)"],
        horizontal=True,
        help="The template supports two consumers. Choose which column to populate.",
        label_visibility="collapsed",
    )
    return 1 if "1" in choice else 2


def render_extraction_results(bill: BillData, issues: list) -> None:
    """Render extracted fields as glass cards with confidence indicators."""

    overall  = bill.confidence.overall
    bar_pct  = int(overall * 100)
    col      = _conf_color(overall)

    # Confidence bar
    st.html(
        f'<div style="display:flex;align-items:center;gap:1rem;padding:.9rem 1.1rem;'
        f'background:rgba(0,200,255,.04);border:1px solid rgba(0,200,255,.13);'
        f'border-radius:18px;margin-bottom:.85rem;">'
        f'<div style="font-family:\'Space Grotesk\',sans-serif;font-size:2rem;'
        f'font-weight:900;color:{col};line-height:1;min-width:68px;">{overall:.0%}</div>'
        f'<div style="flex:1;min-width:0;">'
        f'<div style="font-size:.68rem;color:#8892B0;font-weight:700;'
        f'text-transform:uppercase;letter-spacing:.06em;margin-bottom:5px;">Extraction Confidence</div>'
        f'<div style="height:4px;background:rgba(255,255,255,.07);border-radius:3px;overflow:hidden;margin-bottom:5px;">'
        f'<div style="height:100%;width:{bar_pct}%;border-radius:3px;'
        f'background:linear-gradient(90deg,{col}88,{col});"></div>'
        f'</div>'
        f'<div style="font-size:.67rem;color:#4A5578;">Method: {bill.extraction_method}</div>'
        f'</div>'
        f'</div>'
    )

    # Validation warnings
    if issues:
        items = "".join(
            f'<div style="display:flex;align-items:flex-start;gap:7px;font-size:.75rem;'
            f'color:#FFAA00;padding:2px 0;line-height:1.4;">'
            f'&#9888; <span><b>{f}</b>: {m}</span></div>'
            for f, m in issues
        )
        st.html(
            '<div style="padding:.7rem .95rem;background:rgba(255,170,0,.05);'
            'border:1px solid rgba(255,170,0,.18);border-radius:12px;'
            'border-left:3px solid rgba(255,170,0,.45);margin-bottom:.8rem;">'
            f'<div style="font-size:.69rem;font-weight:800;color:#FFAA00;'
            f'text-transform:uppercase;letter-spacing:.06em;margin-bottom:5px;">'
            f'&#9888; {len(issues)} Validation Notice{"s" if len(issues) != 1 else ""}'
            f'</div>{items}</div>'
        )

    confidences = bill.confidence_display()

    _render_field_card(
        "&#128100;", "Consumer Details",
        [
            ("Consumer Name",  bill.consumer_name,   confidences.get("Consumer Name", 0)),
            ("Consumer No.",   bill.consumer_number, confidences.get("Consumer Number", 0)),
            ("Address",        bill.address,         confidences.get("Address", 0)),
        ], 0,
    )
    _render_field_card(
        "&#128179;", "Billing Details",
        [
            ("Billing Month", bill.billing_month,  confidences.get("Billing Month", 0)),
            ("Bill Date",     bill.bill_date,       confidences.get("Bill Date", 0)),
            ("Due Date",      bill.due_date,        confidences.get("Due Date", 0)),
            ("Bill Amount",
             f"&#8377;{bill.bill_amount:,.0f}" if bill.bill_amount else "",
             confidences.get("Bill Amount", 0)),
            ("Fixed Charges",
             f"&#8377;{bill.fixed_charges:,.0f}" if bill.fixed_charges else "", 0.0),
        ], 1,
    )
    _render_field_card(
        "&#9889;", "Meter &amp; Consumption",
        [
            ("Meter Number",     bill.meter_number, confidences.get("Meter Number", 0)),
            ("Previous Reading",
             str(int(bill.previous_reading)) if bill.previous_reading else "",
             confidences.get("Previous Reading", 0)),
            ("Current Reading",
             str(int(bill.current_reading)) if bill.current_reading else "",
             confidences.get("Current Reading", 0)),
            ("Units Consumed",
             f"{bill.units_consumed:.0f} kWh" if bill.units_consumed else "",
             confidences.get("Units Consumed", 0)),
        ], 2,
    )
    _render_field_card(
        "&#9728;", "Solar Load Summary",
        [
            ("Sanctioned Load", bill.sanctioned_load, confidences.get("Sanctioned Load", 0)),
            ("Load (kW)",
             f"{bill.sanctioned_load_kw:.2f} kW" if bill.sanctioned_load_kw else "",
             confidences.get("Sanctioned Load", 0)),
            ("Tariff Type",    bill.tariff_type,     confidences.get("Tariff Type", 0)),
        ], 3,
    )

    if bill.monthly_history:
        _render_history_chart(bill.monthly_history)


def render_download_button(file_path: str, filename: str) -> None:
    """Render the premium download CTA."""
    with open(file_path, "rb") as f:
        data = f.read()

    st.html(
        '<div style="background:linear-gradient(135deg,rgba(0,200,255,.055),rgba(168,85,247,.055));'
        'border:1px solid rgba(0,200,255,.15);border-radius:22px;'
        'padding:1.3rem;text-align:center;margin-top:.45rem;">'
        '<div style="display:inline-flex;align-items:center;gap:6px;'
        'padding:4px 12px;background:rgba(0,230,118,.07);'
        'border:1px solid rgba(0,230,118,.2);border-radius:16px;'
        'font-size:.72rem;color:#00E676;font-weight:600;margin-bottom:.65rem;">'
        '&#10003;&nbsp; Excel workbook ready &mdash; formulas preserved</div>'
        '<div style="font-size:.88rem;font-weight:700;color:#F0F4FF;margin-bottom:.2rem;">'
        '&#11015; Download Your Smart Workbook</div>'
        '<div style="font-size:.75rem;color:#8892B0;margin-bottom:.85rem;">'
        'All extracted fields populated. Open in Excel to view solar calculations.</div>'
    )
    st.download_button(
        label="⬇  Download Excel Workbook",
        data=data,
        file_name=filename,
        mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        use_container_width=True,
        type="primary",
    )
    st.html('</div>')


def render_metric_cards(bill: BillData) -> None:
    """Animated top-level metric cards with full inline styles."""
    units_val  = f"{bill.units_consumed:.0f} kWh" if bill.units_consumed else "&#8212;"
    amount_val = f"&#8377;{bill.bill_amount:,.0f}" if bill.bill_amount else "&#8212;"
    load_val   = bill.sanctioned_load or "&#8212;"
    conf_val   = f"{bill.confidence.overall:.0%}"
    month_val  = (bill.billing_month or "&#8212;")[:11]

    def _m(icon: str, lbl: str, val: str, accent: str) -> str:
        return (
            f'<div style="background:rgba(5,12,24,.82);'
            f'border:1px solid rgba(0,180,255,.1);border-radius:16px;'
            f'padding:1rem .85rem;text-align:center;position:relative;overflow:hidden;">'
            f'<div style="position:absolute;top:0;left:0;right:0;height:2px;background:{accent};opacity:.8;"></div>'
            f'<div style="position:absolute;inset:0;background:radial-gradient(ellipse 80% 60% at 50% 0%,'
            f'rgba(0,200,255,.05) 0%,transparent 65%);pointer-events:none;"></div>'
            f'<div style="font-size:1.05rem;margin-bottom:.28rem;position:relative;">{icon}</div>'
            f'<div style="font-family:\'Space Grotesk\',sans-serif;font-size:1.35rem;font-weight:800;'
            f'color:#F0F4FF;line-height:1;margin-bottom:.18rem;position:relative;">{val}</div>'
            f'<div style="font-size:.62rem;color:#8892B0;text-transform:uppercase;'
            f'letter-spacing:.08em;font-weight:600;position:relative;">{lbl}</div>'
            f'</div>'
        )

    row1 = (
        _m("&#9889;",   "Units Consumed",  units_val,  "#00C8FF") +
        _m("&#128176;", "Bill Amount",     amount_val, "#FFAA00") +
        _m("&#128267;", "Sanctioned Load", load_val,   "#00E676")
    )
    row2 = (
        _m("&#127919;", "AI Confidence",  conf_val,  "#A855F7") +
        _m("&#128197;", "Billing Month",  month_val, "#00C8FF")
    )

    st.html(
        f'<div style="display:grid;grid-template-columns:repeat(3,1fr);gap:.65rem;margin-bottom:.85rem;">{row1}</div>'
        f'<div style="display:grid;grid-template-columns:repeat(2,1fr);gap:.65rem;margin-bottom:.85rem;max-width:68%;">{row2}</div>'
    )


def render_empty_state() -> None:
    """Polished empty state for the results panel."""
    st.html(
        '<div style="display:flex;flex-direction:column;align-items:center;'
        'justify-content:center;padding:4rem 2rem;text-align:center;">'

        '<div style="width:90px;height:90px;border-radius:50%;'
        'background:radial-gradient(circle,rgba(255,140,0,.12),rgba(0,200,255,.07));'
        'display:flex;align-items:center;justify-content:center;font-size:2.6rem;'
        'margin-bottom:1.3rem;border:1px solid rgba(255,140,0,.14);'
        'box-shadow:0 0 55px rgba(255,140,0,.1),0 0 90px rgba(0,200,255,.06);'
        'animation:floatY 4.5s ease-in-out infinite;">&#9728;</div>'

        '<div style="font-size:.95rem;font-weight:700;color:#8892B0;margin-bottom:.4rem;">'
        'Results will appear here</div>'

        '<div style="font-size:.78rem;color:#4A5578;max-width:205px;'
        'line-height:1.58;margin-bottom:1.3rem;">'
        'Extracted data, confidence scores, and your Excel download will show up after processing.'
        '</div>'

        '<div style="display:flex;flex-direction:column;gap:.35rem;width:100%;max-width:220px;">'

        '<div style="display:flex;align-items:center;gap:8px;padding:7px 12px;'
        'background:rgba(255,255,255,.018);border:1px solid rgba(255,255,255,.045);'
        'border-radius:22px;font-size:.74rem;color:#4A5578;font-weight:500;">'
        '&#9312;&nbsp; Upload your MSEDCL bill</div>'

        '<div style="display:flex;align-items:center;gap:8px;padding:7px 12px;'
        'background:rgba(255,255,255,.018);border:1px solid rgba(255,255,255,.045);'
        'border-radius:22px;font-size:.74rem;color:#4A5578;font-weight:500;">'
        '&#9313;&nbsp; Click Extract &amp; Populate</div>'

        '<div style="display:flex;align-items:center;gap:8px;padding:7px 12px;'
        'background:rgba(255,255,255,.018);border:1px solid rgba(255,255,255,.045);'
        'border-radius:22px;font-size:.74rem;color:#4A5578;font-weight:500;">'
        '&#9314;&nbsp; Review &amp; download Excel</div>'

        '</div>'
        '</div>'
    )


def render_error(message: str) -> None:
    """Styled error card."""
    st.html(
        '<div style="background:rgba(255,77,109,.05);border:1px solid rgba(255,77,109,.2);'
        'border-left:3px solid rgba(255,77,109,.55);border-radius:18px;padding:1rem 1.2rem;margin-bottom:.8rem;">'
        '<div style="display:flex;align-items:center;gap:8px;font-size:.85rem;'
        'font-weight:700;color:#FF4D6D;margin-bottom:.35rem;">&#10060; Processing Failed</div>'
        f'<div style="font-size:.78rem;color:#8892B0;line-height:1.5;font-family:monospace;word-break:break-all;">'
        f'{message}</div>'
        '</div>'
    )


# ── Internal helpers ──────────────────────────────────────────────────────────

def _render_field_card(
    icon: str,
    title: str,
    fields: list,
    delay: int = 0,
) -> None:
    rows = ""
    for label, value, conf in fields:
        chip_html = _chip(conf) if conf > 0 else ""
        val_html = (
            f'<span style="font-size:.82rem;color:#F0F4FF;font-weight:600;'
            f'text-align:right;word-break:break-word;">{value}</span>'
            if value else
            '<span style="font-size:.76rem;color:#2A3550;font-style:italic;">Not extracted</span>'
        )
        rows += (
            f'<div style="{_FIELD_ROW}">'
            f'<span style="font-size:.75rem;color:#8892B0;font-weight:500;flex-shrink:0;">{label}</span>'
            f'<div style="{_FIELD_VAL_WRAP}">{val_html}{chip_html}</div>'
            f'</div>'
        )

    delay_ms = delay * 75
    st.html(
        f'<div style="{_CARD}animation-delay:{delay_ms}ms;">'
        f'<div style="{_CARD_HDR}">'
        f'<div style="{_CARD_ICON}">{icon}</div>'
        f'<span style="{_CARD_LABEL}">{title}</span>'
        f'</div>'
        f'{rows}'
        f'</div>'
    )


def _render_history_chart(monthly_history: list) -> None:
    if not monthly_history:
        return

    max_u = max((r.units for r in monthly_history), default=1) or 1
    ch = 88

    bars = ""
    for i, rec in enumerate(monthly_history):
        pct    = rec.units / max_u
        px     = max(int(pct * ch), 3)
        is_last = i == len(monthly_history) - 1
        bar_bg = "#00E676" if is_last else "rgba(0,200,255,.65)"
        bar_shadow = "box-shadow:0 0 12px rgba(0,230,118,.3);" if is_last else ""
        mo     = str(rec.month)[:7]

        bars += (
            f'<div style="display:flex;flex-direction:column;align-items:center;'
            f'justify-content:flex-end;flex:1;height:100%;gap:3px;">'
            f'<div style="font-size:.58rem;color:#8892B0;font-weight:600;text-align:center;">{int(rec.units)}</div>'
            f'<div style="width:100%;border-radius:4px 4px 0 0;'
            f'background:{bar_bg};min-height:3px;height:{px}px;{bar_shadow}'
            f'animation:barGrow .75s cubic-bezier(.4,0,.2,1) {i*50}ms both;"></div>'
            f'<div style="font-size:.54rem;color:#4A5578;text-align:center;'
            f'white-space:nowrap;overflow:hidden;text-overflow:ellipsis;max-width:100%;">{mo}</div>'
            f'</div>'
        )

    st.html(
        f'<div style="{_CARD}animation-delay:280ms;">'
        f'<div style="{_CARD_HDR}">'
        f'<div style="{_CARD_ICON}">&#128197;</div>'
        f'<span style="{_CARD_LABEL}">Monthly Consumption &mdash; {len(monthly_history)} Months</span>'
        f'</div>'
        f'<div style="overflow-x:auto;padding:.2rem 0;">'
        f'<div style="display:flex;align-items:flex-end;gap:4px;height:96px;min-width:200px;">{bars}</div>'
        f'</div>'
        f'<div style="display:flex;gap:1rem;margin-top:.6rem;padding-top:.45rem;'
        f'border-top:1px solid rgba(255,255,255,.04);font-size:.68rem;color:#4A5578;">'
        f'<span><span style="display:inline-block;width:8px;height:8px;border-radius:2px;'
        f'background:rgba(0,200,255,.65);margin-right:4px;"></span>Past months</span>'
        f'<span><span style="display:inline-block;width:8px;height:8px;border-radius:2px;'
        f'background:#00E676;margin-right:4px;"></span>Latest</span>'
        f'<span style="margin-left:auto;">Units (kWh)</span>'
        f'</div>'
        f'</div>'
    )

    with st.expander("📋 View raw monthly data", expanded=False):
        history_data = [
            {
                "Month": r.month,
                "Units (kWh)": int(r.units),
                "Amount": f"₹{r.amount:,.2f}" if r.amount else "—",
            }
            for r in monthly_history
        ]
        st.dataframe(history_data, use_container_width=True, hide_index=True)
