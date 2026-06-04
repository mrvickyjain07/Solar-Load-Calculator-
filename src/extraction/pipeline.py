"""
Main extraction pipeline — FULLY INSTRUMENTED (debug mode).
Orchestrates: preprocess → Gemini Vision → validate confidence → OCR fallback.

STAGE INSTRUMENTATION:
  [1]  Upload received
  [2]  File converted to image
  [3]  Preprocessing started
  [4]  Preprocessing completed
  [5]  Gemini request built
  [6]  Gemini request sent
  [7]  Gemini response received
  [8]  JSON parsing started
  [9]  JSON parsing completed
  [10] Validation started
  [11] Validation completed
  [12] Excel mapping started
  [13] Excel generation completed
  [14] UI render completed

Every stage:  prints header + timestamp + object metadata
Every stage:  wrapped independently — failure surfaces stage number + full traceback
Debug files:  debug/preprocessed_image.jpg  debug/raw_response.txt  debug/traceback.log
"""

from __future__ import annotations

import json
import os
import sys
import time
import traceback as _traceback
from datetime import datetime
from pathlib import Path
from typing import List, Optional

from PIL import Image

from src.extraction.schema import BillData
from src.preprocessing.image_processor import preprocess_image
from src.preprocessing.pdf_converter import bytes_to_images
from src.utils.config import get_settings
from src.utils.logger import get_logger

logger = get_logger(__name__)

# ── OCR toggle ───────────────────────────────────────────────────────────────
OCR_DISABLED = True

# ── Debug directory (created next to this package root) ─────────────────────
_PKG_ROOT = Path(__file__).resolve().parent.parent.parent   # solar-load-calculator/
_DEBUG_DIR = _PKG_ROOT / "debug"
_DEBUG_DIR.mkdir(exist_ok=True)


# ═══════════════════════════════════════════════════════════════════════════
# Stage instrumentation helpers
# ═══════════════════════════════════════════════════════════════════════════

def _ts() -> str:
    return datetime.now().strftime("%H:%M:%S.%f")[:-3]


def _banner(n: int, label: str) -> None:
    sep = "═" * 62
    msg = (
        f"\n{sep}\n"
        f"  [STAGE {n:02d}] {label}\n"
        f"  Timestamp : {_ts()}\n"
        f"{sep}"
    )
    print(msg, flush=True)
    logger.info("STAGE %02d START — %s", n, label)


def _ok(n: int, **kw) -> None:
    lines = [f"  ✅ STAGE {n:02d} OK  @ {_ts()}"]
    for k, v in kw.items():
        lines.append(f"    {k}: {v}")
    msg = "\n".join(lines)
    print(msg, flush=True)
    logger.info("STAGE %02d DONE  — %s", n,
                " | ".join(f"{k}={v}" for k, v in kw.items()))


def _fail(n: int, exc: Exception, **kw) -> None:
    tb = _traceback.format_exc()
    sep = "!" * 62
    lines = [
        f"\n{sep}",
        f"  ❌ STAGE {n:02d} FAILED @ {_ts()}",
        f"  ExceptionType : {type(exc).__name__}",
        f"  ExceptionMsg  : {exc}",
    ]
    for k, v in kw.items():
        lines.append(f"  {k}: {v!r}"[:200])
    lines += [f"\n  Traceback:\n{tb}", sep]
    msg = "\n".join(lines)
    print(msg, flush=True)
    logger.error("STAGE %02d FAIL  — %s: %s", n, type(exc).__name__, exc)

    # Persist traceback
    tb_path = _DEBUG_DIR / "traceback.log"
    tb_path.write_text(
        f"Run: {datetime.now()}\nFailing stage: {n}\n\n{msg}\n\n{tb}",
        encoding="utf-8",
    )
    logger.error("Traceback saved → %s", tb_path)


def _save_debug(filename: str, content) -> None:
    path = _DEBUG_DIR / filename
    if isinstance(content, bytes):
        path.write_bytes(content)
    elif isinstance(content, (dict, list)):
        path.write_text(json.dumps(content, indent=2, default=str), encoding="utf-8")
    else:
        path.write_text(str(content), encoding="utf-8")
    logger.info("Debug artifact saved → %s", path)


# ═══════════════════════════════════════════════════════════════════════════
# ExtractionPipeline
# ═══════════════════════════════════════════════════════════════════════════

class ExtractionPipeline:
    """
    End-to-end bill extraction pipeline with full stage instrumentation.

    Flow:
        raw bytes / PIL Image
        → [2] PDF/image load
        → [3-4] OpenCV preprocess
        → [5-7] Gemini Vision extraction
        → [8-9] JSON parsing
        → [10-11] Validation
        → BillData
    """

    def __init__(self) -> None:
        settings = get_settings()
        self._threshold = settings.confidence_threshold
        self._gemini: Optional[object] = None
        self._ocr: Optional[object] = None

    def _get_gemini(self):
        if self._gemini is None:
            from src.extraction.vision_extractor import GeminiExtractor
            self._gemini = GeminiExtractor()
        return self._gemini

    def _get_ocr(self):
        if self._ocr is None:
            from src.extraction.ocr_fallback import OCRFallbackExtractor
            self._ocr = OCRFallbackExtractor()
        return self._ocr

    # ── Public entry points ──────────────────────────────────────────────────

    def run_from_bytes(self, file_bytes: bytes, filename: str) -> BillData:
        """
        STAGE 1 + 2: Receive upload → convert to PIL Image.
        """
        # ── STAGE 1 — Upload received ────────────────────────────────────────
        _banner(1, "Upload received")
        t0 = time.perf_counter()
        assert isinstance(file_bytes, bytes), f"Expected bytes, got {type(file_bytes)}"
        assert len(file_bytes) > 0, "file_bytes is empty — nothing to process"
        _ok(1,
            filename=filename,
            size_bytes=len(file_bytes),
            size_kb=f"{len(file_bytes)/1024:.1f} KB",
            duration_ms=f"{(time.perf_counter()-t0)*1000:.1f}ms",
        )

        # ── STAGE 2 — File converted to PIL Image ────────────────────────────
        _banner(2, "File converted to PIL Image")
        t0 = time.perf_counter()
        try:
            images = bytes_to_images(file_bytes, filename)
            raw_image = images[0]
            assert raw_image is not None, "bytes_to_images returned None"
            assert raw_image.width > 0, f"Image width={raw_image.width}"
            assert raw_image.height > 0, f"Image height={raw_image.height}"
            _ok(2,
                pages=len(images),
                image_size=raw_image.size,
                image_mode=raw_image.mode,
                object_type=type(raw_image).__name__,
                duration_ms=f"{(time.perf_counter()-t0)*1000:.1f}ms",
            )
        except Exception as exc:
            _fail(2, exc, filename=filename, file_bytes_len=len(file_bytes))
            raise RuntimeError(
                f"[STAGE 2 FAILED] File→Image conversion failed.\n"
                f"  ExceptionType : {type(exc).__name__}\n"
                f"  ExceptionMsg  : {exc}\n"
                f"  File          : {filename}\n"
                f"Check debug/traceback.log for full trace."
            ) from exc

        return self._run_on_image(raw_image, filename)

    def run_from_path(self, file_path: Path) -> BillData:
        """Run extraction pipeline from a file path."""
        from src.preprocessing.pdf_converter import load_any_bill
        images = load_any_bill(file_path)
        return self._run_on_image(images[0], file_path.name)

    # ── Core pipeline ────────────────────────────────────────────────────────

    def _run_on_image(self, raw_image: Image.Image, filename: str) -> BillData:
        """Internal: run pipeline on a single PIL Image."""

        # ── STAGE 3 — Preprocessing started ─────────────────────────────────
        _banner(3, "Preprocessing started (OpenCV deskew + upscale)")
        print(f"  Input: size={raw_image.size}, mode={raw_image.mode}", flush=True)
        t0 = time.perf_counter()

        # ── STAGE 4 — Preprocessing completed ───────────────────────────────
        try:
            vision_image = preprocess_image(raw_image, for_ocr=False)
            elapsed = time.perf_counter() - t0
            assert vision_image is not None, "preprocess_image returned None"
            assert vision_image.width > 0, f"width={vision_image.width}"
            assert vision_image.height > 0, f"height={vision_image.height}"

            _banner(4, "Preprocessing completed")

            # Save preprocessed image artifact
            pp_path = _DEBUG_DIR / "preprocessed_image.jpg"
            vision_image.save(str(pp_path), "JPEG", quality=90)

            _ok(4,
                output_size=vision_image.size,
                output_mode=vision_image.mode,
                artifact=str(pp_path),
                duration_ms=f"{elapsed*1000:.1f}ms",
            )
        except Exception as exc:
            _fail(3, exc,
                  input_size=str(raw_image.size),
                  input_mode=raw_image.mode)
            raise RuntimeError(
                f"[STAGE 3/4 FAILED] Image preprocessing failed.\n"
                f"  ExceptionType : {type(exc).__name__}\n"
                f"  ExceptionMsg  : {exc}\n"
                f"  Input size    : {raw_image.size}\n"
                f"Check debug/traceback.log for full trace."
            ) from exc

        # ── STAGE 5 — Gemini request built ───────────────────────────────────
        _banner(5, "Gemini request built — initialising extractor")
        t0 = time.perf_counter()
        try:
            settings = get_settings()
            print(f"  Model           : {settings.gemini_model}", flush=True)
            print(f"  API key present : {bool(settings.gemini_api_key)}", flush=True)
            print(f"  API key prefix  : {settings.gemini_api_key[:8]}...", flush=True)
            print(f"  Confidence thr  : {self._threshold}", flush=True)

            gemini = self._get_gemini()
            _ok(5,
                model=gemini._model_name,
                image_size=vision_image.size,
                duration_ms=f"{(time.perf_counter()-t0)*1000:.1f}ms",
            )
        except Exception as exc:
            _fail(5, exc)
            raise RuntimeError(
                f"[STAGE 5 FAILED] GeminiExtractor initialisation failed.\n"
                f"  ExceptionType : {type(exc).__name__}\n"
                f"  ExceptionMsg  : {exc}\n"
                f"Check debug/traceback.log for full trace."
            ) from exc

        # ── STAGES 6-9 — Gemini call + JSON parse ────────────────────────────
        _banner(6, "Gemini request sent")
        gemini_error: Optional[Exception] = None
        bill_data: Optional[BillData] = None
        t0 = time.perf_counter()

        try:
            bill_data = gemini.extract(vision_image, source_filename=filename)
            elapsed = time.perf_counter() - t0

            _banner(7, "Gemini response received + JSON parsed")
            assert bill_data is not None, "gemini.extract() returned None"
            _ok(7,
                extraction_method=bill_data.extraction_method,
                confidence_overall=f"{bill_data.confidence.overall:.3f}",
                consumer_number=repr(bill_data.consumer_number),
                bill_amount=bill_data.bill_amount,
                units_consumed=bill_data.units_consumed,
                duration_sec=f"{elapsed:.2f}s",
            )

        except Exception as exc:
            elapsed = time.perf_counter() - t0
            gemini_error = exc
            _fail(6, exc,
                  model=getattr(getattr(self, '_gemini', None), '_model_name', 'unknown'),
                  image_size=str(vision_image.size),
                  duration_sec=f"{elapsed:.2f}s")

        # ── STAGE 3 decision: OCR fallback or raise ──────────────────────────
        if bill_data is not None and bill_data.confidence.overall >= self._threshold:
            logger.info(
                "[3/3] Gemini result accepted (confidence %.2f >= threshold %.2f).",
                bill_data.confidence.overall, self._threshold,
            )
        elif OCR_DISABLED:
            logger.error("[3/3] OCR is DISABLED. Exposing raw Gemini failure.")
            if gemini_error is not None:
                raise type(gemini_error)(
                    f"[STAGE 6/7 FAILED — GEMINI ERROR, OCR DISABLED]\n\n"
                    f"  ExceptionType : {type(gemini_error).__name__}\n"
                    f"  ExceptionMsg  : {gemini_error}\n\n"
                    f"  Model used    : {getattr(getattr(self, '_gemini', None), '_model_name', 'unknown')}\n"
                    f"  File          : {filename}\n"
                    f"  Duration      : {elapsed:.2f}s\n\n"
                    f"Check debug/traceback.log for full traceback.\n"
                    f"Check debug/raw_response.txt for what Gemini actually returned."
                ) from gemini_error
            elif bill_data is None:
                raise RuntimeError(
                    f"[STAGE 7 FAILED — GEMINI RETURNED NO DATA]\n\n"
                    f"  Gemini returned no data AND no error.\n"
                    f"  Model     : {getattr(getattr(self, '_gemini', None), '_model_name', 'unknown')}\n"
                    f"  File      : {filename}\n"
                    f"  Check API key and model name in .env"
                )
            else:
                logger.warning(
                    "[3/3] Gemini returned LOW-confidence data (%.2f). "
                    "Proceeding anyway (OCR disabled).",
                    bill_data.confidence.overall,
                )
        else:
            logger.info("[3/3] Checking OCR fallback availability...")
            ocr = self._get_ocr()
            if ocr.is_available():
                logger.info("[3/3] Running OCR fallback...")
                ocr_image = preprocess_image(raw_image, for_ocr=True)
                try:
                    ocr_data = ocr.extract(ocr_image, source_filename=filename)
                    if bill_data is not None:
                        bill_data = _merge_extractions(bill_data, ocr_data)
                        logger.info("[3/3] Merged Gemini + OCR results.")
                    else:
                        bill_data = ocr_data
                        logger.info("[3/3] Using OCR-only result.")
                except Exception as e:
                    logger.error("[3/3] OCR extraction error: %s", e)
            else:
                logger.warning("[3/3] OCR is unavailable (Tesseract not installed).")
                if bill_data is None:
                    raise RuntimeError(
                        f"[STAGE 6/7 FAILED — GEMINI ERROR + OCR UNAVAILABLE]\n\n"
                        f"  Gemini Error: {gemini_error}\n\n"
                        f"  To enable OCR fallback, install Tesseract from:\n"
                        f"  https://github.com/UB-Mannheim/tesseract/wiki"
                    ) from gemini_error
                else:
                    logger.warning(
                        "[3/3] Proceeding with low-confidence Gemini data (no OCR)."
                    )

        # ── STAGE 10-11 — Validation ─────────────────────────────────────────
        _banner(10, "Validation started")

        # Final check: at least one key field must be non-empty
        if bill_data is None or (
            not getattr(bill_data, "consumer_number", None)
            and not getattr(bill_data, "bill_amount", None)
            and not getattr(bill_data, "meter_number", None)
        ):
            _banner(11, "Validation FAILED — all key fields empty")
            print(f"  consumer_number : {getattr(bill_data, 'consumer_number', 'N/A')!r}", flush=True)
            print(f"  meter_number    : {getattr(bill_data, 'meter_number', 'N/A')!r}", flush=True)
            print(f"  bill_amount     : {getattr(bill_data, 'bill_amount', 'N/A')!r}", flush=True)
            logger.error(
                "STAGE 10/11 — Final validation failed: no meaningful data from %s",
                filename,
            )
            raise ValueError(
                f"[STAGE 10/11 FAILED — ALL KEY FIELDS EMPTY]\n\n"
                f"  consumer_number : {getattr(bill_data, 'consumer_number', 'N/A')!r}\n"
                f"  meter_number    : {getattr(bill_data, 'meter_number', 'N/A')!r}\n"
                f"  bill_amount     : {getattr(bill_data, 'bill_amount', 'N/A')!r}\n\n"
                f"  File : {filename}\n\n"
                f"  Gemini extracted data but ALL key identifiers are empty.\n"
                f"  Check debug/parsed_json.json and debug/raw_response.txt.\n"
                f"  Possible causes:\n"
                f"    1. Image quality too low / not an MSEDCL bill\n"
                f"    2. Gemini model returned valid JSON but all blank values\n"
                f"    3. Image is rotated/cropped — check debug/preprocessed_image.jpg"
            )

        _banner(11, "Validation completed")
        _ok(11,
            consumer_name=repr(bill_data.consumer_name),
            consumer_number=repr(bill_data.consumer_number),
            meter_number=repr(bill_data.meter_number),
            bill_amount=bill_data.bill_amount,
            units_consumed=bill_data.units_consumed,
            confidence_overall=f"{bill_data.confidence.overall:.3f}",
            extraction_method=bill_data.extraction_method,
        )

        logger.info(
            "Pipeline complete — method=%s, confidence=%.2f",
            bill_data.extraction_method,
            bill_data.confidence.overall,
        )
        return bill_data


# ═══════════════════════════════════════════════════════════════════════════
# Merge helper
# ═══════════════════════════════════════════════════════════════════════════

def _merge_extractions(primary: BillData, fallback: BillData) -> BillData:
    """
    Merge two BillData instances: use primary field if non-empty, else fallback.
    Updates extraction_method to 'gemini+ocr'.
    """
    merged = primary.model_copy()

    def _fill(field: str) -> None:
        primary_val = getattr(primary, field)
        fallback_val = getattr(fallback, field)
        is_empty = (
            primary_val == "" or primary_val == 0 or primary_val == 0.0
            or primary_val is None or primary_val == []
        )
        if is_empty and fallback_val:
            object.__setattr__(merged, field, fallback_val)

    for f in [
        "consumer_name", "consumer_number", "meter_number",
        "bill_date", "due_date", "billing_month",
        "units_consumed", "previous_reading", "current_reading",
        "bill_amount", "fixed_charges",
        "sanctioned_load", "sanctioned_load_kw",
        "tariff_type", "address", "monthly_history",
    ]:
        _fill(f)

    object.__setattr__(merged, "extraction_method", "gemini+ocr")
    return merged
