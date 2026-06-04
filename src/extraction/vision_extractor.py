"""
Gemini Vision API extractor for MSEDCL electricity bills.
Sends preprocessed bill image to Gemini with a structured prompt
and parses the JSON response into a BillData schema.

Stage instrumentation:
  [6]  Gemini request sent (per attempt)
  [7]  Gemini response received
  [8]  JSON parsing started
  [9]  JSON parsing completed

Debug artifacts saved on every run:
  debug/raw_response.txt   — raw Gemini text from both attempts
  debug/parsed_json.json   — successfully parsed dict
"""

from __future__ import annotations

import json
import re
import time
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, Optional, Tuple

import google.generativeai as genai
from PIL import Image

from src.extraction.schema import BillData, ConfidenceScores, MonthlyReading
from src.utils.config import get_settings
from src.utils.logger import get_logger

logger = get_logger(__name__)

# ── Debug directory ──────────────────────────────────────────────────────────
_PKG_ROOT = Path(__file__).resolve().parent.parent.parent
_DEBUG_DIR = _PKG_ROOT / "debug"
_DEBUG_DIR.mkdir(exist_ok=True)

_raw_response_lines: list[str] = []   # accumulates across attempts


def _ts() -> str:
    return datetime.now().strftime("%H:%M:%S.%f")[:-3]


def _stage_print(n: int, label: str, **kw) -> None:
    """Print a stage status line (appears in terminal from run_app.bat)."""
    print(f"  [STAGE {n:02d}] {label}  @ {_ts()}", flush=True)
    for k, v in kw.items():
        print(f"    {k}: {v}", flush=True)

# ─────────────────────────────────────────────────────────────
# Primary structured extraction prompt for MSEDCL Maharashtra bills
# ─────────────────────────────────────────────────────────────
EXTRACTION_PROMPT = """\
You are an expert at reading Maharashtra MSEDCL electricity bills (written in English and Marathi).

Analyze this electricity bill image and extract the following information.
Return ONLY a valid JSON object — no markdown, no explanation, no extra text.
Do NOT wrap the response in ```json``` fences. Output raw JSON only.

Required JSON structure:
{
  "consumer_name": "Full name of consumer/account holder",
  "consumer_number": "Consumer account number (ग्राहक क्रमांक)",
  "meter_number": "Meter number (मिटर क्रमांक)",
  "bill_date": "Bill date in DD-MM-YYYY format (देयक दिनांक)",
  "due_date": "Payment due date in DD-MM-YYYY format",
  "billing_month": "Month the bill is for, e.g. January-2026",
  "units_consumed": 137,
  "previous_reading": 18292,
  "current_reading": 18429,
  "bill_amount": 3440.00,
  "fixed_charges": 130.00,
  "sanctioned_load": "1.00 KW",
  "sanctioned_load_kw": 1.0,
  "tariff_type": "90/LT I Res 1-Phase",
  "address": "Full consumer address",
  "monthly_history": [
    {"month": "Feb-2025", "units": 82, "amount": null},
    {"month": "Jan-2026", "units": 137, "amount": 3440.00}
  ],
  "confidence": {
    "consumer_name": 0.95,
    "consumer_number": 0.98,
    "bill_date": 0.90,
    "due_date": 0.90,
    "units_consumed": 0.98,
    "sanctioned_load": 0.95,
    "tariff_type": 0.90,
    "meter_number": 0.95,
    "bill_amount": 0.98,
    "address": 0.85,
    "billing_month": 0.90,
    "current_reading": 0.95,
    "previous_reading": 0.95,
    "monthly_history": 0.92
  }
}

Rules:
- monthly_history: oldest month first, most recent month LAST, max 12 entries
- If a field is unclear, use "" for strings, 0 for numbers, 0.0 for confidence
- Consumer number is typically a 12-digit number
- bill_amount = net payable amount (अंतिम देय रक्कम)
- sanctioned_load_kw = numeric value only (e.g. 1.0 for "1.00 KW")
- IMPORTANT: Output must be complete valid JSON — do not truncate mid-object

Return ONLY the JSON object, nothing else.
"""

# ─────────────────────────────────────────────────────────────
# Fallback minimal prompt — used when full response is truncated
# ─────────────────────────────────────────────────────────────
MINIMAL_PROMPT = """\
You are reading an MSEDCL Maharashtra electricity bill.
Extract ONLY these key fields and return as compact JSON (no monthly_history, no confidence):

{
  "consumer_name": "",
  "consumer_number": "",
  "meter_number": "",
  "bill_date": "",
  "due_date": "",
  "billing_month": "",
  "units_consumed": 0,
  "previous_reading": 0,
  "current_reading": 0,
  "bill_amount": 0.0,
  "fixed_charges": 0.0,
  "sanctioned_load": "",
  "sanctioned_load_kw": 0.0,
  "tariff_type": "",
  "address": ""
}

Return ONLY raw JSON. No markdown fences. No extra text.
"""


class GeminiExtractor:
    """Extracts bill data from images using Google Gemini Vision API."""

    def __init__(self) -> None:
        settings = get_settings()
        genai.configure(api_key=settings.gemini_api_key)
        self.model = genai.GenerativeModel(settings.gemini_model)
        self._model_name = settings.gemini_model
        logger.info("GeminiExtractor initialized with model: %s", settings.gemini_model)

    def extract(self, image: Image.Image, source_filename: str = "") -> BillData:
        """
        Extract structured bill data from a PIL Image using Gemini Vision.

        Strategy:
          Attempt 1 — Full prompt, 8192 tokens.
          If response is truncated/unparseable → Attempt 2 — Minimal prompt, 2048 tokens.
          Any other failure raises immediately.
        """
        logger.info(
            "Calling Gemini model: %s | file: %s | image_size: %s",
            self._model_name, source_filename, image.size,
        )

        # Clear accumulated raw response lines for this run
        _raw_response_lines.clear()
        _raw_response_lines.append(
            f"=== GEMINI DEBUG RUN  {datetime.now()} ==="
            f"\nModel: {self._model_name}  |  File: {source_filename}"
            f"\nImage size: {image.size}\n"
        )

        # ── STAGE 6 / Attempt 1: Full prompt ──────────────────────────────────
        _stage_print(6, f"Gemini request sent — Attempt 1 (full prompt, max_tokens=8192)",
                     model=self._model_name, image_size=image.size)
        t_a1 = time.perf_counter()
        raw1, err1 = self._call_gemini(image, EXTRACTION_PROMPT, max_tokens=8192)
        dur_a1 = time.perf_counter() - t_a1

        if raw1:
            # ── STAGE 7 — response received ────────────────────────────────────
            _stage_print(7, "Gemini response received (Attempt 1)",
                         length=f"{len(raw1)} chars",
                         duration_sec=f"{dur_a1:.2f}s",
                         first_80=repr(raw1[:80]),
                         last_40=repr(raw1[-40:]))
            logger.info("[STAGE 7] Attempt 1 raw: %d chars", len(raw1))
            logger.info("[STAGE 7] Attempt 1 first 300: %s", raw1[:300])

            _raw_response_lines.append(
                f"\n\n--- ATTEMPT 1 (full prompt) ---"
                f"\nLength: {len(raw1)} chars  |  Duration: {dur_a1:.2f}s"
                f"\n\n{raw1}"
            )
            self._flush_raw_response()

            truncated = _is_truncated(raw1)
            if truncated:
                logger.warning("[STAGE 8] Attempt 1 TRUNCATED — switching to minimal prompt.")
                _stage_print(8, "JSON parsing SKIPPED — response truncated, retrying")
            else:
                # ── STAGE 8 — JSON parsing ─────────────────────────────────────
                _stage_print(8, "JSON parsing started — Attempt 1")
                try:
                    data = self._parse_and_validate(raw1, source_filename)
                    # ── STAGE 9 — JSON parsed ──────────────────────────────────
                    _stage_print(9, "JSON parsing completed — Attempt 1",
                                 consumer_number=repr(data.consumer_number),
                                 bill_amount=data.bill_amount,
                                 confidence=f"{data.confidence.overall:.3f}")
                    self._save_parsed_json(data)
                    return data
                except (json.JSONDecodeError, ValueError) as parse_err:
                    logger.warning("[STAGE 8] Attempt 1 parse failed: %s — retrying.", parse_err)
                    _stage_print(8, f"JSON parse FAILED on Attempt 1: {type(parse_err).__name__}: {parse_err}")
                    _raw_response_lines.append(
                        f"\n\n--- ATTEMPT 1 PARSE ERROR ---\n{parse_err}"
                    )
                    self._flush_raw_response()
        else:
            _stage_print(7, f"Attempt 1 returned NO response  |  Error: {err1}",
                         duration_sec=f"{dur_a1:.2f}s")
            logger.error("[STAGE 7] Attempt 1 returned no text. Error: %s", err1)
            _raw_response_lines.append(
                f"\n\n--- ATTEMPT 1 FAILED (no response) ---\nError: {err1}"
            )
            self._flush_raw_response()

        # ── STAGE 6 / Attempt 2: Minimal prompt ───────────────────────────────
        _stage_print(6, "Gemini request sent — Attempt 2 (minimal prompt, max_tokens=2048)")
        logger.info("[STAGE 6] Attempt 2: Sending minimal prompt...")
        t_a2 = time.perf_counter()
        raw2, err2 = self._call_gemini(image, MINIMAL_PROMPT, max_tokens=2048)
        dur_a2 = time.perf_counter() - t_a2

        if raw2:
            _stage_print(7, "Gemini response received (Attempt 2)",
                         length=f"{len(raw2)} chars",
                         duration_sec=f"{dur_a2:.2f}s",
                         first_80=repr(raw2[:80]))
            logger.info("[STAGE 7] Attempt 2 raw: %d chars", len(raw2))
            logger.info("[STAGE 7] Attempt 2 first 300: %s", raw2[:300])

            _raw_response_lines.append(
                f"\n\n--- ATTEMPT 2 (minimal prompt) ---"
                f"\nLength: {len(raw2)} chars  |  Duration: {dur_a2:.2f}s"
                f"\n\n{raw2}"
            )
            self._flush_raw_response()

            _stage_print(8, "JSON parsing started — Attempt 2")
            try:
                data = self._parse_and_validate(raw2, source_filename, minimal=True)
                _stage_print(9, "JSON parsing completed — Attempt 2",
                             consumer_number=repr(data.consumer_number),
                             bill_amount=data.bill_amount)
                self._save_parsed_json(data)
                return data
            except (json.JSONDecodeError, ValueError) as parse_err:
                _raw_response_lines.append(
                    f"\n\n--- ATTEMPT 2 PARSE ERROR ---\n{parse_err}"
                )
                self._flush_raw_response()
                raise ValueError(
                    f"[STAGE 8/9 FAILED] JSON parsing failed on BOTH attempts.\n\n"
                    f"  Attempt 2 parse error : {parse_err}\n"
                    f"  Attempt 2 raw (first 500): {raw2[:500]}\n\n"
                    f"  Check debug/raw_response.txt for the full Gemini output."
                ) from parse_err
        else:
            _stage_print(7, f"Attempt 2 ALSO returned NO response  |  Error: {err2}")
            logger.error("[STAGE 7] Attempt 2 returned no text. Error: %s", err2)
            _raw_response_lines.append(
                f"\n\n--- ATTEMPT 2 FAILED (no response) ---\nError: {err2}"
            )
            self._flush_raw_response()

        # Both attempts failed at API level
        raise RuntimeError(
            f"[STAGE 6/7 FAILED] Gemini API call failed on BOTH attempts.\n\n"
            f"  Attempt 1 error : {err1}\n"
            f"  Attempt 2 error : {err2}\n\n"
            f"  Model used      : {self._model_name}\n"
            f"  Check debug/raw_response.txt for details.\n"
            f"  Run diagnose_gemini.py to test API independently."
        )

    def _call_gemini(
        self,
        image: Image.Image,
        prompt: str,
        max_tokens: int,
    ) -> Tuple[Optional[str], Optional[Exception]]:
        """
        Makes a single Gemini API call.
        Returns (raw_text, None) on success or (None, exception) on failure.
        Never raises — returns (None, exc) so callers see the error.
        """
        try:
            logger.info(
                "[_call_gemini] Sending request: model=%s max_tokens=%d image_size=%s",
                self._model_name, max_tokens, image.size,
            )
            response = self.model.generate_content(
                [prompt, image],
                generation_config=genai.types.GenerationConfig(
                    temperature=0.1,
                    max_output_tokens=max_tokens,
                ),
            )
            # Log finish reason if available
            try:
                finish = response.candidates[0].finish_reason if response.candidates else "unknown"
                logger.info("[_call_gemini] finish_reason=%s", finish)
                print(f"    finish_reason: {finish}", flush=True)
                if str(finish) not in ("1", "STOP", "FinishReason.STOP"):
                    logger.warning(
                        "[_call_gemini] Non-STOP finish reason: %s — response may be incomplete",
                        finish,
                    )
            except Exception:
                pass

            if not response.text or not response.text.strip():
                logger.error("[_call_gemini] Gemini returned EMPTY text (finish_reason above).")
                return None, ValueError(
                    f"Gemini returned an empty response text.\n"
                    f"  Model: {self._model_name}\n"
                    f"  max_tokens: {max_tokens}\n"
                    f"  Image size: {image.size}\n"
                    f"  This often means the model refused the request or hit a safety filter."
                )
            logger.info("[_call_gemini] Got %d chars of text.", len(response.text.strip()))
            return response.text.strip(), None
        except Exception as exc:
            logger.error("[_call_gemini] API call raised %s: %s", type(exc).__name__, exc)
            import traceback as _tb
            logger.error("[_call_gemini] Traceback:\n%s", _tb.format_exc())
            return None, exc

    def _flush_raw_response(self) -> None:
        """Write accumulated raw response lines to debug/raw_response.txt."""
        try:
            path = _DEBUG_DIR / "raw_response.txt"
            path.write_text(
                "\n".join(_raw_response_lines),
                encoding="utf-8",
            )
            logger.info("[DEBUG] raw_response.txt updated → %s", path)
        except Exception as e:
            logger.warning("[DEBUG] Could not write raw_response.txt: %s", e)

    def _save_parsed_json(self, bill: BillData) -> None:
        """Save the successfully parsed BillData dict to debug/parsed_json.json."""
        try:
            path = _DEBUG_DIR / "parsed_json.json"
            path.write_text(
                json.dumps(bill.model_dump(), indent=2, default=str),
                encoding="utf-8",
            )
            logger.info("[DEBUG] parsed_json.json saved → %s", path)
        except Exception as e:
            logger.warning("[DEBUG] Could not write parsed_json.json: %s", e)

    def _parse_and_validate(
        self, raw: str, source_filename: str, minimal: bool = False
    ) -> BillData:
        """
        Parse raw Gemini text into BillData.
        Raises ValueError or json.JSONDecodeError on failure.
        """
        data = _safe_parse_json(raw)

        # Fill in defaults for fields that minimal prompt omits
        data.setdefault("monthly_history", [])
        data.setdefault("confidence", {})
        data["extraction_method"] = "gemini"
        data["source_filename"] = source_filename

        bill = BillData(**data)

        # Reject if all key fields are empty
        if (
            not getattr(bill, "consumer_number", None)
            and not getattr(bill, "meter_number", None)
            and not getattr(bill, "bill_amount", None)
        ):
            raise ValueError(
                f"All key fields (consumer_number, meter_number, bill_amount) are empty.\n"
                f"Raw (first 300): {raw[:300]}"
            )

        logger.info(
            "Extraction successful — method=%s, confidence=%.2f",
            "gemini_minimal" if minimal else "gemini",
            bill.confidence.overall,
        )
        return bill


# ─────────────────────────────────────────────────────────────
# Module-level helpers
# ─────────────────────────────────────────────────────────────

def _is_truncated(raw: str) -> bool:
    """
    Heuristically detect if a JSON response was cut off mid-stream.
    Returns True if the text does not end with a closing brace/bracket.
    """
    stripped = raw.rstrip()
    # A complete JSON object must end with } or ]
    if not stripped:
        return True
    last_char = stripped[-1]
    if last_char not in ('}', ']', '"', '0', '1', '2', '3', '4', '5', '6', '7', '8', '9'):
        logger.debug("Truncation check: last char is '%s' — likely truncated.", last_char)
        return True
    # Try counting braces
    depth = 0
    for ch in stripped:
        if ch == '{':
            depth += 1
        elif ch == '}':
            depth -= 1
    if depth != 0:
        logger.debug("Truncation check: brace depth=%d (not 0) — likely truncated.", depth)
        return True
    return False


def _safe_parse_json(raw: str) -> Dict[str, Any]:
    """
    Robustly parse a JSON string from Gemini output.

    Steps:
    1. Strip markdown fences (```json ... ```)
    2. Extract the first {...} block
    3. Try json.loads directly
    4. If that fails, apply common repairs and retry
    5. If still failing, raise a clear ValueError
    """
    # Step 1: Strip markdown fences
    cleaned = re.sub(r"```(?:json)?", "", raw, flags=re.IGNORECASE).strip()
    cleaned = re.sub(r"```\s*$", "", cleaned).strip()

    # Step 2: Extract the outermost { ... } block
    match = re.search(r"\{.*\}", cleaned, re.DOTALL)
    if not match:
        raise ValueError(
            f"No JSON object found in Gemini response. "
            f"Response starts with: {cleaned[:200]!r}"
        )

    json_str = match.group(0)

    # Step 3: Direct parse
    try:
        return json.loads(json_str)
    except json.JSONDecodeError as e:
        logger.warning("Direct JSON parse failed: %s — applying repairs...", e)

    # Step 4: Repair and retry
    repaired = _repair_json(json_str)
    try:
        return json.loads(repaired)
    except json.JSONDecodeError as e2:
        raise ValueError(
            f"JSON parsing failed after repair.\n"
            f"Original error: {e2}\n"
            f"Repaired JSON (first 400): {repaired[:400]}\n"
            f"Original raw (first 400): {raw[:400]}"
        ) from e2


def _repair_json(s: str) -> str:
    """Apply common JSON repairs."""
    # Remove trailing commas before } or ]
    s = re.sub(r",\s*([}\]])", r"\1", s)
    # Replace single quotes with double quotes (carefully)
    s = re.sub(r"(?<![\\])'", '"', s)
    # Remove control characters that break JSON
    s = re.sub(r"[\x00-\x08\x0b\x0c\x0e-\x1f]", "", s)
    return s
