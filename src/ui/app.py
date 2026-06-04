"""
EnergyBae -- Premium Streamlit Application (v3).
AI-powered electricity bill extraction and solar load calculator.

Run with: streamlit run main.py
"""

from __future__ import annotations

import sys
import time
from pathlib import Path

import streamlit as st

# -- Path bootstrap ------------------------------------------------------------
_root = Path(__file__).resolve().parent.parent.parent
if str(_root) not in sys.path:
    sys.path.insert(0, str(_root))

from src.excel.excel_writer import ExcelWriter
from src.extraction.pipeline import ExtractionPipeline
from src.ui.components import (
    render_bill_preview,
    render_consumer_selector,
    render_download_button,
    render_empty_state,
    render_extraction_results,
    render_header,
    render_metric_cards,
    render_upload_section,
)
from src.ui.styles import get_premium_css, get_logo_b64
from src.validation.validators import validate_bill_data
from src.utils.logger import get_logger

logger = get_logger(__name__)


# -- Page configuration --------------------------------------------------------
st.set_page_config(
    page_title="EnergyBae — AI Solar Load Calculator",
    page_icon="⚡",
    layout="wide",
    initial_sidebar_state="expanded",
)

# -- Inject premium CSS --------------------------------------------------------
st.html(get_premium_css())


def main() -> None:
    """Main EnergyBae application entry point."""

    # -- Session state ---------------------------------------------------------
    defaults = {
        "bill_data": None,
        "validation_issues": [],
        "output_path": None,
        "processing_time": None,
    }
    for key, val in defaults.items():
        if key not in st.session_state:
            st.session_state[key] = val

    # -- Hero section ----------------------------------------------------------
    render_header()

    # Section divider
    st.html(
        '<hr style="border:none;height:1px;'
        'background:linear-gradient(90deg,transparent,rgba(0,180,255,.15),transparent);'
        'margin:0 0 1.5rem 0;">'
    )

    # -- Two-column main layout ------------------------------------------------
    left_col, right_col = st.columns([1, 1], gap="large")

    # ══ LEFT: Upload, Preview, Controls ═══════════════════════════════════════
    with left_col:
        st.html(
            '<div style="display:flex;align-items:center;gap:9px;margin-bottom:1rem;">'
            '<span style="font-size:.65rem;font-weight:800;color:#4A5578;'
            'letter-spacing:.1em;text-transform:uppercase;white-space:nowrap;">'
            '📤 Upload &amp; Configure</span>'
            '<div style="flex:1;height:1px;background:linear-gradient(90deg,rgba(0,200,255,.15),transparent);"></div>'
            '</div>'
        )

        uploaded_file = render_upload_section()

        if uploaded_file is not None:
            if not uploaded_file.name.lower().endswith(".pdf"):
                render_bill_preview(uploaded_file.getvalue())
            else:
                st.info("📄 PDF uploaded — will process the first page automatically.")

            st.html('<div style="height:.5rem;"></div>')

            consumer_slot = render_consumer_selector()

            st.html('<div style="height:.4rem;"></div>')

            if st.button(
                "🚀 Extract & Populate Excel",
                type="primary",
                use_container_width=True,
                key="extract_btn",
            ):
                _run_pipeline_from_upload(uploaded_file, consumer_slot)

    # ══ RIGHT: Results, Metrics, Download ═════════════════════════════════════
    with right_col:
        st.html(
            '<div style="display:flex;align-items:center;gap:9px;margin-bottom:1rem;">'
            '<span style="font-size:.65rem;font-weight:800;color:#4A5578;'
            'letter-spacing:.1em;text-transform:uppercase;white-space:nowrap;">'
            '📊 Extracted Results</span>'
            '<div style="flex:1;height:1px;background:linear-gradient(90deg,rgba(0,200,255,.15),transparent);"></div>'
            '</div>'
        )

        if st.session_state.bill_data is not None:
            bill   = st.session_state.bill_data
            issues = st.session_state.validation_issues

            render_metric_cards(bill)
            render_extraction_results(bill, issues)

            if st.session_state.output_path:
                out_path = Path(st.session_state.output_path)
                render_download_button(str(out_path), out_path.name)

                if st.session_state.processing_time:
                    st.html(
                        f'<div style="display:inline-flex;align-items:center;gap:5px;'
                        f'padding:4px 10px;background:rgba(255,255,255,.035);'
                        f'border:1px solid rgba(255,255,255,.065);border-radius:10px;'
                        f'font-size:.68rem;color:#4A5578;margin-top:.5rem;">'
                        f'⏳ Processed in {st.session_state.processing_time:.1f} s'
                        f'</div>'
                    )
        else:
            render_empty_state()

    # ══ PREMIUM SIDEBAR ════════════════════════════════════════════════════════
    with st.sidebar:
        _logo = get_logo_b64()

        # -- Logo & Brand --
        if _logo:
            st.html(
                '<div style="padding:1.6rem 1.2rem 1.2rem;text-align:center;'
                'border-bottom:1px solid rgba(0,200,255,.07);'
                'background:linear-gradient(180deg,rgba(0,200,255,.025),transparent);">'
                f'<img src="{_logo}" alt="EnergyBae" style="height:72px;width:auto;'
                'border-radius:16px;background:#fff;padding:4px;'
                'box-shadow:0 0 36px rgba(0,200,255,.2),0 8px 24px rgba(0,0,0,.4);"/>'
                '<div style="font-family:\'Space Grotesk\',sans-serif;font-size:1.08rem;'
                'font-weight:800;color:#F0F4FF;margin-top:.65rem;letter-spacing:-.022em;">'
                'EnergyBae</div>'
                '<div style="font-size:.65rem;color:#4A5578;margin-top:3px;letter-spacing:.025em;">'
                'Smart Solar Intelligence Platform</div>'
                '<div style="display:inline-flex;align-items:center;gap:5px;'
                'padding:4px 11px;background:rgba(255,140,0,.09);'
                'border:1px solid rgba(255,140,0,.22);border-radius:14px;'
                'font-size:.62rem;font-weight:700;color:#FF8C00;'
                'margin-top:.7rem;letter-spacing:.03em;">'
                '☀ Solar AI v1.0</div>'
                '</div>'
            )
        else:
            st.html(
                '<div style="padding:1.6rem 1.2rem 1.2rem;text-align:center;'
                'border-bottom:1px solid rgba(0,200,255,.07);">'
                '<div style="font-size:2rem;margin-bottom:.5rem;">⚡</div>'
                '<div style="font-family:\'Space Grotesk\',sans-serif;font-size:1.08rem;'
                'font-weight:800;color:#F0F4FF;">EnergyBae</div>'
                '<div style="font-size:.65rem;color:#4A5578;margin-top:3px;">'
                'Smart Solar Intelligence Platform</div>'
                '<div style="display:inline-flex;align-items:center;gap:5px;'
                'padding:4px 11px;background:rgba(255,140,0,.09);'
                'border:1px solid rgba(255,140,0,.22);border-radius:14px;'
                'font-size:.62rem;font-weight:700;color:#FF8C00;margin-top:.7rem;">'
                '☀ Solar AI v1.0</div>'
                '</div>'
            )

        # -- About --
        st.html(
            '<div style="padding:.8rem 1.2rem;">'
            '<div style="display:flex;align-items:center;gap:7px;font-size:.62rem;'
            'font-weight:800;color:#4A5578;text-transform:uppercase;letter-spacing:.11em;'
            'margin-bottom:.65rem;">About</div>'
            '<div style="font-size:.77rem;color:#8892B0;line-height:1.65;padding:.3rem 0;">'
            'EnergyBae uses Google Gemini Vision AI to extract data from MSEDCL '
            'electricity bills and auto-populate a solar sizing Excel workbook for '
            'accurate load analysis and system sizing.'
            '</div>'
            '</div>'
        )

        st.divider()

        # -- Contact Us --
        def _contact_row(icon: str, label: str, value: str) -> str:
            return (
                '<div style="display:flex;align-items:center;gap:10px;padding:7px 0;'
                'border-bottom:1px solid rgba(255,255,255,.03);">'
                f'<div style="width:30px;height:30px;border-radius:8px;'
                'background:rgba(0,200,255,.08);border:1px solid rgba(0,200,255,.12);'
                'display:flex;align-items:center;justify-content:center;font-size:13px;flex-shrink:0;">'
                f'{icon}</div>'
                '<div>'
                f'<div style="font-size:.61rem;color:#4A5578;font-weight:500;line-height:1.2;">{label}</div>'
                f'<div style="font-size:.75rem;color:#8892B0;font-weight:600;line-height:1.2;">{value}</div>'
                '</div>'
                '</div>'
            )

        st.html(
            '<div style="padding:.8rem 1.2rem;">'
            '<div style="display:flex;align-items:center;gap:7px;font-size:.62rem;'
            'font-weight:800;color:#4A5578;text-transform:uppercase;letter-spacing:.11em;'
            'margin-bottom:.65rem;">Contact Us</div>'
            + _contact_row("✉", "Email", "info@energybae.in")
            + _contact_row("📞", "Support", "+91 98765 43210")
            + _contact_row("🌐", "Website", "www.energybae.in")
            + _contact_row("📍", "Location", "Pune, Maharashtra")
            + '</div>'
        )

        st.divider()

        # -- Footer --
        st.html(
            '<div style="padding:.85rem 1.2rem 1.4rem;text-align:center;'
            'border-top:1px solid rgba(255,255,255,.035);margin-top:.2rem;">'
            '<div style="font-size:.6rem;color:#4A5578;line-height:1.75;letter-spacing:.01em;">'
            'EnergyBae v1.0 &nbsp;&bull;&nbsp; AI Solar Intelligence<br>'
            '&copy; 2024 EnergyBae Technologies<br>'
            'All rights reserved'
            '</div>'
            '</div>'
        )


# -- Pipeline helpers ----------------------------------------------------------

def _run_pipeline_from_upload(uploaded_file: object, consumer_slot: int) -> None:
    """Run the extraction pipeline on an uploaded file object."""
    start_time = time.time()
    st.session_state.output_path = None
    st.session_state.bill_data   = None

    with st.status("⚡ Processing your bill...", expanded=True) as status:
        try:
            st.write("📥 Loading and converting image...")
            pipeline = ExtractionPipeline()

            st.write("🤖 Sending to Gemini Vision AI (may take 5–30 s)...")
            bill_data = pipeline.run_from_bytes(
                uploaded_file.getvalue(),
                uploaded_file.name,
            )

            st.write("✅ Validating extracted fields...")
            corrected, issues = validate_bill_data(bill_data)

            st.write("📊 Populating Excel template...")
            writer   = ExcelWriter()
            out_path = writer.write(corrected, consumer_slot=consumer_slot)

            elapsed = time.time() - start_time
            st.session_state.bill_data        = corrected
            st.session_state.validation_issues = issues
            st.session_state.output_path       = str(out_path)
            st.session_state.processing_time   = elapsed

            status.update(
                label=f"✅ Done in {elapsed:.1f} s — Excel ready!",
                state="complete",
                expanded=False,
            )

        except Exception as exc:
            _handle_pipeline_error(exc, status)


def _run_pipeline_from_path(path: Path, consumer_slot: int = 1) -> None:
    """Run the extraction pipeline on a local file path."""
    start_time = time.time()
    st.session_state.output_path = None
    st.session_state.bill_data   = None

    with st.status("⚡ Processing bill...", expanded=True) as status:
        try:
            st.write("📥 Loading bill from disk...")
            pipeline = ExtractionPipeline()

            st.write("🤖 Sending to Gemini Vision AI (may take 5–30 s)...")
            bill_data = pipeline.run_from_path(path)

            st.write("✅ Validating extracted fields...")
            corrected, issues = validate_bill_data(bill_data)

            st.write("📊 Populating Excel template...")
            writer   = ExcelWriter()
            out_path = writer.write(corrected, consumer_slot=consumer_slot)

            elapsed = time.time() - start_time
            st.session_state.bill_data        = corrected
            st.session_state.validation_issues = issues
            st.session_state.output_path       = str(out_path)
            st.session_state.processing_time   = elapsed

            status.update(
                label=f"✅ Done in {elapsed:.1f} s — Excel ready!",
                state="complete",
                expanded=False,
            )

        except Exception as exc:
            _handle_pipeline_error(exc, status)


def _handle_pipeline_error(exc: Exception, status: object) -> None:
    """Unified error handler — user-friendly, no raw tracebacks shown by default."""
    import traceback

    error_type = type(exc).__name__
    error_msg  = str(exc)
    tb         = traceback.format_exc()
    logger.exception("Pipeline failed: %s", exc)

    stage_hint = ""
    for token in ["STAGE 2", "STAGE 3", "STAGE 4", "STAGE 5",
                  "STAGE 6", "STAGE 7", "STAGE 8", "STAGE 9",
                  "STAGE 10", "STAGE 11"]:
        if token in error_msg:
            stage_hint = f" — {token}"
            break

    status.update(
        label=f"❌ Failed{stage_hint}: {error_type}",
        state="error",
    )

    st.html(
        '<div style="background:rgba(255,77,109,.05);border:1px solid rgba(255,77,109,.2);'
        'border-left:3px solid rgba(255,77,109,.55);border-radius:18px;padding:1rem 1.2rem;margin-bottom:.8rem;">'
        '<div style="display:flex;align-items:center;gap:8px;font-size:.85rem;'
        'font-weight:700;color:#FF4D6D;margin-bottom:.35rem;">❌ Processing Failed</div>'
        f'<div style="font-size:.78rem;color:#8892B0;line-height:1.5;'
        f'font-family:monospace;word-break:break-all;"><b>{error_type}</b>{stage_hint}<br>{error_msg}</div>'
        '</div>'
    )

    with st.expander("🔍 Technical details", expanded=False):
        st.code(tb, language="python")


if __name__ == "__main__":
    main()
