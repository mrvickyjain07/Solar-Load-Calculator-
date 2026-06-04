"""
=============================================================
  Solar Load Calculator — FULL PIPELINE DEBUG SCRIPT
  Phases 1-6: Instrument → Failure Boundaries → Artifacts
               → Validate → Reproduce → Root Cause Report
=============================================================

Run from solar-load-calculator directory:
    python debug_pipeline.py

Outputs (in debug/):
    raw_response.txt        Gemini raw text (attempt 1 + 2)
    preprocessed_image.jpg  Image sent to Gemini
    parsed_json.json        Parsed dict from Gemini
    excel_mapping.json      Field→cell mapping used
    traceback.log           Full traceback of any failure
    stage_log.txt           Per-stage timing + metadata
"""

from __future__ import annotations

import json
import os
import sys
import time
import traceback
from datetime import datetime
from pathlib import Path
from typing import Any, Optional

# ── Resolve project root ────────────────────────────────────────────────────
PROJECT_ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(PROJECT_ROOT))

# ── Debug output directory ──────────────────────────────────────────────────
DEBUG_DIR = PROJECT_ROOT / "debug"
DEBUG_DIR.mkdir(exist_ok=True)

SAMPLE_IMAGE = PROJECT_ROOT / "sample_bills" / "Samplebill1.jpeg"

# ── Timestamps ──────────────────────────────────────────────────────────────
RUN_START = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

# ── Stage log buffer ────────────────────────────────────────────────────────
_stage_log_lines: list[str] = []


# ═══════════════════════════════════════════════════════════════════════════
# Helpers
# ═══════════════════════════════════════════════════════════════════════════

def _ts() -> str:
    return datetime.now().strftime("%H:%M:%S.%f")[:-3]


def _sep(char: str = "─", width: int = 60) -> str:
    return char * width


def stage_header(n: int, name: str) -> None:
    line = f"\n{'═'*60}\n  [STAGE {n}] {name}\n  Timestamp: {_ts()}\n{'═'*60}"
    print(line)
    _stage_log_lines.append(line)


def stage_ok(n: int, **kwargs) -> None:
    lines = [f"  ✅ STAGE {n} — OK @ {_ts()}"]
    for k, v in kwargs.items():
        lines.append(f"    {k}: {v}")
    msg = "\n".join(lines)
    print(msg)
    _stage_log_lines.append(msg)


def stage_fail(n: int, exc: Exception, inputs: dict | None = None) -> None:
    tb = traceback.format_exc()
    lines = [
        f"\n{'!'*60}",
        f"  ❌ STAGE {n} FAILED @ {_ts()}",
        f"  Exception type : {type(exc).__name__}",
        f"  Exception msg  : {exc}",
    ]
    if inputs:
        lines.append("  Inputs:")
        for k, v in inputs.items():
            lines.append(f"    {k}: {v!r}"[:200])
    lines.append(f"\n  Full traceback:\n{tb}")
    lines.append("!"*60)
    msg = "\n".join(lines)
    print(msg)
    _stage_log_lines.append(msg)

    # Persist traceback
    tb_file = DEBUG_DIR / "traceback.log"
    tb_file.write_text(
        f"Run: {RUN_START}\nFailing stage: {n}\n\n{msg}\n\nFull traceback:\n{tb}",
        encoding="utf-8",
    )
    print(f"\n  📁 Traceback saved: {tb_file}")


def save_debug(filename: str, content: Any) -> None:
    path = DEBUG_DIR / filename
    if isinstance(content, bytes):
        path.write_bytes(content)
    elif isinstance(content, dict) or isinstance(content, list):
        path.write_text(json.dumps(content, indent=2, default=str), encoding="utf-8")
    else:
        path.write_text(str(content), encoding="utf-8")
    print(f"  📁 Saved: {path}")


def flush_stage_log() -> None:
    log_file = DEBUG_DIR / "stage_log.txt"
    log_file.write_text(
        f"Run: {RUN_START}\n\n" + "\n".join(_stage_log_lines),
        encoding="utf-8",
    )


# ═══════════════════════════════════════════════════════════════════════════
# MAIN DEBUG RUNNER
# ═══════════════════════════════════════════════════════════════════════════

def main() -> None:
    print(_sep("═"))
    print(f"  SOLAR LOAD CALCULATOR — DEBUG RUN")
    print(f"  Run started : {RUN_START}")
    print(f"  Image       : {SAMPLE_IMAGE}")
    print(f"  Python      : {sys.version.split()[0]}")
    print(f"  Debug dir   : {DEBUG_DIR}")
    print(_sep("═"))

    # ── Validate test image exists ──────────────────────────────────────────
    if not SAMPLE_IMAGE.exists():
        print(f"❌ Sample image not found: {SAMPLE_IMAGE}")
        print("   Place Samplebill1.jpeg in solar-load-calculator/sample_bills/")
        sys.exit(1)

    # ══════════════════════════════════════════════════════════════════════
    # STAGE 1 — Upload received (read raw bytes)
    # ══════════════════════════════════════════════════════════════════════
    stage_header(1, "Upload received — reading raw bytes")
    t0 = time.perf_counter()
    file_bytes: Optional[bytes] = None
    try:
        file_bytes = SAMPLE_IMAGE.read_bytes()
        elapsed = time.perf_counter() - t0
        stage_ok(1,
            filename=SAMPLE_IMAGE.name,
            size_bytes=len(file_bytes),
            duration_ms=f"{elapsed*1000:.1f}ms",
        )
    except Exception as exc:
        stage_fail(1, exc, inputs={"path": str(SAMPLE_IMAGE)})
        flush_stage_log()
        sys.exit(1)

    # ══════════════════════════════════════════════════════════════════════
    # STAGE 2 — File converted to PIL Image
    # ══════════════════════════════════════════════════════════════════════
    stage_header(2, "File converted to PIL Image")
    t0 = time.perf_counter()
    raw_image = None
    try:
        from src.preprocessing.pdf_converter import bytes_to_images
        images = bytes_to_images(file_bytes, SAMPLE_IMAGE.name)
        raw_image = images[0]
        elapsed = time.perf_counter() - t0
        assert raw_image is not None, "bytes_to_images returned None"
        assert raw_image.width > 0, f"Image width={raw_image.width}"
        assert raw_image.height > 0, f"Image height={raw_image.height}"
        stage_ok(2,
            pages=len(images),
            image_size=raw_image.size,
            image_mode=raw_image.mode,
            object_type=type(raw_image).__name__,
            duration_ms=f"{(time.perf_counter()-t0)*1000:.1f}ms",
        )
    except Exception as exc:
        stage_fail(2, exc, inputs={"filename": SAMPLE_IMAGE.name, "bytes": len(file_bytes)})
        flush_stage_log()
        sys.exit(1)

    # ══════════════════════════════════════════════════════════════════════
    # STAGE 3 — Preprocessing started
    # ══════════════════════════════════════════════════════════════════════
    stage_header(3, "Preprocessing started")
    t0 = time.perf_counter()
    print(f"  Input:  size={raw_image.size}, mode={raw_image.mode}")
    vision_image = None
    try:
        from src.preprocessing.image_processor import preprocess_image
        vision_image = preprocess_image(raw_image, for_ocr=False)
        elapsed = time.perf_counter() - t0

        # ── STAGE 4 — Preprocessing completed ──────────────────────────────
        stage_header(4, "Preprocessing completed")
        assert vision_image is not None, "preprocess_image returned None"
        assert vision_image.width > 0, f"Output width={vision_image.width}"
        assert vision_image.height > 0, f"Output height={vision_image.height}"

        # Persist preprocessed image
        pp_path = DEBUG_DIR / "preprocessed_image.jpg"
        vision_image.save(str(pp_path), "JPEG", quality=90)

        stage_ok(4,
            output_size=vision_image.size,
            output_mode=vision_image.mode,
            saved_to=str(pp_path),
            duration_ms=f"{elapsed*1000:.1f}ms",
        )
    except Exception as exc:
        stage_fail(4, exc, inputs={
            "input_size": str(raw_image.size),
            "input_mode": raw_image.mode,
        })
        flush_stage_log()
        sys.exit(1)

    # ══════════════════════════════════════════════════════════════════════
    # STAGE 5 — Gemini request built
    # ══════════════════════════════════════════════════════════════════════
    stage_header(5, "Gemini request built — initialising GeminiExtractor")
    t0 = time.perf_counter()
    gemini_extractor = None
    try:
        from src.utils.config import get_settings
        settings = get_settings()
        print(f"  Model           : {settings.gemini_model}")
        print(f"  API key present : {bool(settings.gemini_api_key)}")
        print(f"  API key prefix  : {settings.gemini_api_key[:8]}...")

        from src.extraction.vision_extractor import GeminiExtractor, EXTRACTION_PROMPT, MINIMAL_PROMPT
        gemini_extractor = GeminiExtractor()
        elapsed = time.perf_counter() - t0
        stage_ok(5,
            model=gemini_extractor._model_name,
            prompt_length=len(EXTRACTION_PROMPT),
            image_size=vision_image.size,
            duration_ms=f"{elapsed*1000:.1f}ms",
        )
    except Exception as exc:
        stage_fail(5, exc, inputs={"model": getattr(settings, "gemini_model", "?")})
        flush_stage_log()
        sys.exit(1)

    # ══════════════════════════════════════════════════════════════════════
    # STAGE 6 — Gemini request sent (Attempt 1: full prompt)
    # ══════════════════════════════════════════════════════════════════════
    stage_header(6, "Gemini request sent — Attempt 1 (full prompt, max_tokens=8192)")
    t0 = time.perf_counter()
    raw1: Optional[str] = None
    err1: Optional[Exception] = None
    try:
        import google.generativeai as genai
        from src.extraction.vision_extractor import EXTRACTION_PROMPT, _is_truncated
        raw1, err1 = gemini_extractor._call_gemini(vision_image, EXTRACTION_PROMPT, max_tokens=8192)
        elapsed = time.perf_counter() - t0

        # ── STAGE 7 — Gemini response received ─────────────────────────────
        stage_header(7, "Gemini response received (Attempt 1)")
        if raw1:
            assert len(raw1) > 0, "Response is empty string"
            truncated = _is_truncated(raw1)
            stage_ok(7,
                response_length=f"{len(raw1)} chars",
                model=gemini_extractor._model_name,
                duration_sec=f"{elapsed:.2f}s",
                truncated=truncated,
                first_100_chars=repr(raw1[:100]),
                last_50_chars=repr(raw1[-50:]),
            )
            # Save raw response
            save_debug("raw_response.txt",
                f"=== ATTEMPT 1 (full prompt) ===\nLength: {len(raw1)} chars\nTruncated: {truncated}\n\n{raw1}")
        else:
            print(f"  ⚠️  Attempt 1 returned NO text. Error: {err1}")
            stage_ok(7, result="empty/None", error=str(err1), duration_sec=f"{elapsed:.2f}s")
            save_debug("raw_response.txt", f"=== ATTEMPT 1 FAILED ===\nError: {err1}\n")

    except Exception as exc:
        stage_fail(7, exc, inputs={
            "model": gemini_extractor._model_name,
            "image_size": str(vision_image.size),
        })
        flush_stage_log()
        sys.exit(1)

    # ══════════════════════════════════════════════════════════════════════
    # STAGE 8 — JSON parsing started (Attempt 1)
    # ══════════════════════════════════════════════════════════════════════
    stage_header(8, "JSON parsing started — Attempt 1")
    t0 = time.perf_counter()
    parsed_data: Optional[dict] = None

    if raw1 and not _is_truncated(raw1):
        try:
            from src.extraction.vision_extractor import _safe_parse_json
            parsed_data = _safe_parse_json(raw1)
            elapsed = time.perf_counter() - t0

            # ── STAGE 9 — JSON parsing completed ───────────────────────────
            stage_header(9, "JSON parsing completed — Attempt 1")
            assert isinstance(parsed_data, dict), f"Parsed result is {type(parsed_data)}, not dict"
            keys_found = list(parsed_data.keys())
            stage_ok(9,
                keys_found=len(keys_found),
                key_list=keys_found,
                duration_ms=f"{elapsed*1000:.1f}ms",
            )
            save_debug("parsed_json.json", parsed_data)

        except Exception as exc:
            print(f"  ⚠️  Attempt 1 JSON parse failed: {type(exc).__name__}: {exc}")
            print("      → Will fall through to Attempt 2 (minimal prompt)")
            save_debug("parsed_json.json", {"attempt1_error": str(exc), "raw_first_400": raw1[:400] if raw1 else ""})
    else:
        reason = "truncated" if raw1 else "empty response"
        print(f"  ⚠️  Skipping Attempt 1 parse ({reason}) — falling back to minimal prompt")

    # ══════════════════════════════════════════════════════════════════════
    # If attempt 1 failed, try attempt 2 (minimal prompt)
    # ══════════════════════════════════════════════════════════════════════
    if parsed_data is None:
        stage_header(6, "Gemini request sent — Attempt 2 (minimal prompt, max_tokens=2048)")
        t0 = time.perf_counter()
        try:
            from src.extraction.vision_extractor import MINIMAL_PROMPT
            raw2, err2 = gemini_extractor._call_gemini(vision_image, MINIMAL_PROMPT, max_tokens=2048)
            elapsed = time.perf_counter() - t0

            stage_header(7, "Gemini response received (Attempt 2)")
            if raw2:
                stage_ok(7,
                    response_length=f"{len(raw2)} chars",
                    duration_sec=f"{elapsed:.2f}s",
                    first_100_chars=repr(raw2[:100]),
                )
                existing = (DEBUG_DIR / "raw_response.txt").read_text(encoding="utf-8")
                save_debug("raw_response.txt", existing + f"\n\n=== ATTEMPT 2 (minimal prompt) ===\nLength: {len(raw2)} chars\n\n{raw2}")

                stage_header(8, "JSON parsing started — Attempt 2")
                try:
                    from src.extraction.vision_extractor import _safe_parse_json
                    parsed_data = _safe_parse_json(raw2)
                    stage_header(9, "JSON parsing completed — Attempt 2")
                    assert isinstance(parsed_data, dict), f"Parsed result is {type(parsed_data)}"
                    stage_ok(9, keys_found=list(parsed_data.keys()))
                    save_debug("parsed_json.json", parsed_data)
                except Exception as exc:
                    stage_fail(8, exc, inputs={"raw2_first_400": raw2[:400]})
                    flush_stage_log()
                    print("\n⛔ ROOT CAUSE: JSON cannot be parsed from either Gemini attempt")
                    sys.exit(1)
            else:
                print(f"  ❌ Attempt 2 also returned no text. Error: {err2}")
                existing = (DEBUG_DIR / "raw_response.txt").read_text(encoding="utf-8")
                save_debug("raw_response.txt", existing + f"\n\n=== ATTEMPT 2 FAILED ===\nError: {err2}\n")
                flush_stage_log()
                print("\n⛔ ROOT CAUSE: Both Gemini API calls returned empty/None response")
                print(f"   Attempt 1 error: {err1}")
                print(f"   Attempt 2 error: {err2}")
                sys.exit(1)

        except Exception as exc:
            stage_fail(6, exc, inputs={"prompt": "MINIMAL_PROMPT"})
            flush_stage_log()
            sys.exit(1)

    # ══════════════════════════════════════════════════════════════════════
    # STAGE 10 — Validation started (build BillData + validate)
    # ══════════════════════════════════════════════════════════════════════
    stage_header(10, "Validation started — building BillData from parsed JSON")
    t0 = time.perf_counter()
    bill_data = None
    try:
        from src.extraction.schema import BillData
        from src.utils.config import get_settings
        settings = get_settings()

        parsed_data.setdefault("monthly_history", [])
        parsed_data.setdefault("confidence", {})
        parsed_data["extraction_method"] = "gemini"
        parsed_data["source_filename"] = SAMPLE_IMAGE.name

        print(f"  consumer_number : {parsed_data.get('consumer_number', '<missing>')!r}")
        print(f"  meter_number    : {parsed_data.get('meter_number', '<missing>')!r}")
        print(f"  bill_amount     : {parsed_data.get('bill_amount', '<missing>')!r}")
        print(f"  units_consumed  : {parsed_data.get('units_consumed', '<missing>')!r}")

        bill_data = BillData(**parsed_data)
        elapsed = time.perf_counter() - t0

        assert bill_data is not None
        assert isinstance(bill_data.consumer_number, str), f"consumer_number type: {type(bill_data.consumer_number)}"

        # ── STAGE 11 — Validation completed ────────────────────────────────
        stage_header(11, "Validation completed — checking required fields")

        from src.validation.validators import validate_bill_data
        corrected, issues = validate_bill_data(bill_data)

        # Required field assertions
        REQUIRED = ["consumer_number", "meter_number", "bill_amount"]
        missing = [f for f in REQUIRED if not getattr(corrected, f, None)]

        stage_ok(11,
            consumer_name=corrected.consumer_name,
            consumer_number=corrected.consumer_number,
            meter_number=corrected.meter_number,
            bill_date=corrected.bill_date,
            due_date=corrected.due_date,
            units_consumed=corrected.units_consumed,
            bill_amount=corrected.bill_amount,
            sanctioned_load=corrected.sanctioned_load,
            confidence_overall=corrected.confidence.overall,
            validation_issues=len(issues),
            missing_required=missing,
            duration_ms=f"{elapsed*1000:.1f}ms",
        )

        if issues:
            print("\n  Validation issues:")
            for field, msg in issues:
                print(f"    ⚠️  [{field}] {msg}")

        if missing:
            print(f"\n  ⚠️  Missing required fields: {missing}")
            print("      Pipeline will raise ValueError — this may be the root cause!")

        bill_data = corrected

    except Exception as exc:
        stage_fail(10, exc, inputs={
            "parsed_keys": list(parsed_data.keys()) if parsed_data else [],
            "consumer_number": parsed_data.get("consumer_number", "?") if parsed_data else "?",
        })
        flush_stage_log()
        sys.exit(1)

    # ══════════════════════════════════════════════════════════════════════
    # STAGE 12 — Excel mapping started
    # ══════════════════════════════════════════════════════════════════════
    stage_header(12, "Excel mapping started — loading mapping.json + template")
    t0 = time.perf_counter()
    out_path = None
    try:
        from src.utils.config import get_settings
        settings = get_settings()

        mapping_path = settings.mapping_abs
        template_path = settings.template_abs

        print(f"  Mapping path    : {mapping_path} (exists={mapping_path.exists()})")
        print(f"  Template path   : {template_path} (exists={template_path.exists()})")

        assert mapping_path.exists(), f"mapping.json not found: {mapping_path}"
        assert template_path.exists(), f"template.xlsx not found: {template_path}"

        with open(mapping_path, encoding="utf-8") as f:
            mapping = json.load(f)
        save_debug("excel_mapping.json", mapping)
        print(f"  Mapping keys    : {list(mapping.keys())}")

        # ── STAGE 13 — Excel generation completed ──────────────────────────
        stage_header(13, "Excel generation — writing bill data to template")

        from src.excel.excel_writer import ExcelWriter
        writer = ExcelWriter()
        out_path = writer.write(bill_data, consumer_slot=1)
        elapsed = time.perf_counter() - t0

        assert out_path.exists(), f"Output file not created: {out_path}"
        file_size = out_path.stat().st_size

        stage_ok(13,
            output_path=str(out_path),
            file_size_bytes=file_size,
            duration_ms=f"{elapsed*1000:.1f}ms",
        )

    except Exception as exc:
        stage_fail(12, exc, inputs={
            "consumer_name": getattr(bill_data, "consumer_name", "?"),
            "consumer_slot": 1,
        })
        flush_stage_log()
        sys.exit(1)

    # ══════════════════════════════════════════════════════════════════════
    # STAGE 14 — UI render completed (summary)
    # ══════════════════════════════════════════════════════════════════════
    stage_header(14, "UI render — final extracted data summary")

    print("\n" + _sep("─"))
    print("  EXTRACTED FIELDS:")
    print(_sep("─"))
    for field, value in bill_data.to_display_dict().items():
        print(f"  {field:<25}: {value}")
    print(_sep("─"))
    print(f"\n  Monthly history entries: {len(bill_data.monthly_history)}")
    for entry in bill_data.monthly_history:
        print(f"    {entry.month}: {entry.units} units, ₹{entry.amount}")
    print(_sep("─"))
    print(f"  Confidence (overall): {bill_data.confidence.overall:.3f}")
    print(_sep("─"))

    stage_ok(14,
        excel_output=str(out_path),
        fields_extracted=len([v for v in bill_data.to_display_dict().values() if v]),
        history_months=len(bill_data.monthly_history),
        confidence=bill_data.confidence.overall,
    )

    # ══════════════════════════════════════════════════════════════════════
    # FINAL REPORT
    # ══════════════════════════════════════════════════════════════════════
    flush_stage_log()

    print(f"\n{'═'*60}")
    print("  ✅ ALL 14 STAGES PASSED — NO FAILURE FOUND")
    print(f"{'═'*60}")
    print(f"  Excel output : {out_path}")
    print(f"\n  Debug artifacts saved in: {DEBUG_DIR}")
    print(f"    - stage_log.txt")
    print(f"    - raw_response.txt")
    print(f"    - preprocessed_image.jpg")
    print(f"    - parsed_json.json")
    print(f"    - excel_mapping.json")
    print(f"{'═'*60}\n")


if __name__ == "__main__":
    main()
