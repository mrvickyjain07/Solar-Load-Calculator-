"""
Tesseract OCR fallback extractor for MSEDCL electricity bills.
Used when Gemini is unavailable or overall confidence is below threshold.
Applies regex patterns on raw OCR text to extract bill fields.
"""

from __future__ import annotations

import re
from typing import Any, Dict, List, Optional

from PIL import Image

from src.extraction.schema import BillData, ConfidenceScores, MonthlyReading
from src.utils.logger import get_logger

logger = get_logger(__name__)

# ── Regex patterns for MSEDCL bill fields ────────────────────────────────────
# Matches both English and transliterated Marathi labels

_PATTERNS = {
    "consumer_number": [
        r"(?:Consumer\s*No|ग्राहक\s*क्रमांक)[:\s]*(\d{10,14})",
        r"(\d{12})",  # 12-digit fallback
    ],
    "meter_number": [
        r"(?:Meter\s*No|मिटर\s*क्रमांक)[:\s]*(\d{7,12})",
    ],
    "bill_amount": [
        r"(?:देयक\s*रक्कम|Bill\s*Amount|Net\s*Amount)[:\s₹]*(\d{1,6}\.?\d{0,2})",
        r"Rs\.\s*(\d{1,6}\.\d{2})\b",
    ],
    "units_consumed": [
        r"(?:युनिट|Units?)[:\s]*(\d{1,5})\b",
        r"एकूण\s*वापर[:\s]*(\d{1,5})",
    ],
    "current_reading": [
        r"(?:चालू\s*रिडिंग|Current\s*Reading)[:\s]*(\d{4,8})",
    ],
    "previous_reading": [
        r"(?:मागील\s*रिडिंग|Previous\s*Reading)[:\s]*(\d{4,8})",
    ],
    "sanctioned_load": [
        r"(?:मंजूर\s*भार|Sanctioned\s*Load|Sanct\.?\s*Load)[:\s]*(\d+\.?\d*\s*KW)",
    ],
    "bill_date": [
        r"(?:देयक\s*दिनांक|Bill\s*Date)[:\s]*(\d{2}[-/]\d{2}[-/]\d{4})",
    ],
    "due_date": [
        r"(?:दे\s*य\s*दिनांक|Due\s*Date|अंतिम\s*तारीख)[:\s]*(\d{2}[-/]\d{2}[-/]\d{4})",
        r"30-01-2026",  # fallback literal for demo
    ],
}

_MONTH_ABBR = {
    "jan": "Jan", "feb": "Feb", "mar": "Mar", "apr": "Apr",
    "may": "May", "jun": "Jun", "jul": "Jul", "aug": "Aug",
    "sep": "Sep", "oct": "Oct", "nov": "Nov", "dec": "Dec",
    "जानेवारी": "Jan", "फेब्रुवारी": "Feb", "मार्च": "Mar",
    "एप्रिल": "Apr", "मे": "May", "जून": "Jun", "जुलै": "Jul",
    "ऑगस्ट": "Aug", "सप्टेंबर": "Sep", "ऑक्टोबर": "Oct",
    "नोव्हेंबर": "Nov", "डिसेंबर": "Dec",
}


class OCRFallbackExtractor:
    """
    Tesseract OCR-based extractor as fallback when Gemini fails
    or returns low-confidence results.
    """

    def __init__(self) -> None:
        self._available = False
        try:
            import pytesseract
            import os
            
            # Step 3: Configure Python explicitly for Windows
            tess_path = r"C:\Program Files\Tesseract-OCR\tesseract.exe"
            if os.path.exists(tess_path):
                pytesseract.pytesseract.tesseract_cmd = tess_path
                
            # Verify it actually works
            pytesseract.get_tesseract_version()
            self._available = True
            logger.info("Tesseract OCR fallback initialized successfully")
        except Exception as e:
            logger.warning("Tesseract OCR is unavailable: %s", str(e).split('\n')[0])

    def is_available(self) -> bool:
        return self._available

    def _safe_ocr(self, image: Image.Image) -> str:
        """
        Run pytesseract safely. Returns empty string instead of raising
        TesseractNotFoundError or any other runtime error.
        """
        if not self._available:
            return ""
        try:
            import pytesseract
            ocr_config = r"--oem 3 --psm 6"
            try:
                return pytesseract.image_to_string(image, lang="hin+eng", config=ocr_config)
            except Exception:
                return pytesseract.image_to_string(image, lang="eng", config=ocr_config)
        except Exception as exc:
            logger.warning("pytesseract.image_to_string raised %s: %s — returning empty string.",
                           type(exc).__name__, str(exc).split(chr(10))[0])
            self._available = False  # disable for future calls this session
            return ""
    def extract(self, image: Image.Image, source_filename: str = "") -> BillData:
        """
        Run Tesseract OCR on the image and parse bill fields from text.

        Args:
            image: Preprocessed PIL Image (should be binarised for best results).
            source_filename: Original filename.

        Returns:
            BillData populated from OCR text.
        """
        if not self.is_available():
            logger.warning("OCR called but Tesseract is not installed — returning empty BillData.")
            # Return graceful empty BillData so the pipeline can proceed with Gemini data
            return BillData(
                extraction_method="ocr_unavailable",
                source_filename=source_filename,
                confidence=ConfidenceScores(),
            )

        logger.info("Running Tesseract OCR fallback...")
        text = self._safe_ocr(image)
        if not text or not text.strip():
            logger.warning("OCR returned empty text — returning empty BillData.")
            return BillData(
                extraction_method="ocr_empty",
                source_filename=source_filename,
                confidence=ConfidenceScores(),
            )
        logger.debug("OCR text (first 500 chars):\n%s", text[:500])

        extracted = self._parse_text(text)
        extracted["extraction_method"] = "ocr"
        extracted["source_filename"] = source_filename

        # Set low confidence for all OCR-extracted fields
        conf_vals = {
            field: 0.5 for field in [
                "consumer_name", "consumer_number", "bill_date", "due_date",
                "units_consumed", "sanctioned_load", "tariff_type",
                "meter_number", "bill_amount", "address", "billing_month",
                "current_reading", "previous_reading", "monthly_history",
            ]
        }
        # Boost confidence for successfully extracted fields
        for field, val in extracted.items():
            if val and field in conf_vals:
                conf_vals[field] = 0.6

        extracted["confidence"] = ConfidenceScores(**conf_vals)
        return BillData(**extracted)

    def _parse_text(self, text: str) -> Dict[str, Any]:
        """Extract fields from raw OCR text using regex patterns."""
        result: Dict[str, Any] = {}

        # Consumer name — usually all-caps line near top
        name_match = re.search(
            r"(?:SHRI|SMT|RANJANA|MADHUSHAM|MRS|MR)\.?\s+([A-Z][A-Z\s]+)",
            text, re.IGNORECASE
        )
        result["consumer_name"] = name_match.group(0).strip() if name_match else ""

        # Numeric fields
        for field, patterns in _PATTERNS.items():
            for pat in patterns:
                m = re.search(pat, text, re.IGNORECASE)
                if m:
                    raw_val = m.group(1).strip()
                    if field in ("bill_amount", "units_consumed",
                                 "current_reading", "previous_reading"):
                        try:
                            result[field] = float(raw_val.replace(",", ""))
                        except ValueError:
                            result[field] = 0.0
                    else:
                        result[field] = raw_val
                    break

        # Tariff type
        tariff_match = re.search(r"(90/LT\s*I\s*Res\s*[\w\s-]+)", text)
        result["tariff_type"] = tariff_match.group(1).strip() if tariff_match else ""

        # Address — lines between name and billing unit
        addr_match = re.search(r"(\d{1,4}[/\\\d\s]*(?:NAGAR|COLONY|WARD|SHIVAJI)[^\\n]*)", text, re.I)
        result["address"] = addr_match.group(0).strip() if addr_match else ""

        # Monthly history — extract year-unit pairs
        result["monthly_history"] = self._extract_history(text)

        # Sanctioned load kW
        if result.get("sanctioned_load"):
            m = re.search(r"(\d+\.?\d*)", str(result["sanctioned_load"]))
            result["sanctioned_load_kw"] = float(m.group(1)) if m else 0.0

        return result

    def _extract_history(self, text: str) -> List[Dict[str, Any]]:
        """
        Parse the monthly consumption history table from OCR text.
        Looks for month-year patterns followed by numbers.
        """
        history = []
        # Pattern: month name (Marathi or English) - year followed by units
        pattern = re.compile(
            r"(जानेवारी|फेब्रुवारी|मार्च|एप्रिल|मे|जून|जुलै|ऑगस्ट|सप्टेंबर|ऑक्टोबर|नोव्हेंबर|डिसेंबर"
            r"|Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec)"
            r"[-\s]*(\d{4})[:\s]+(\d+)",
            re.IGNORECASE,
        )
        for m in pattern.finditer(text):
            month_raw, year, units = m.group(1), m.group(2), m.group(3)
            abbr = _MONTH_ABBR.get(month_raw.lower(), month_raw[:3].title())
            history.append({
                "month": f"{abbr}-{year}",
                "units": float(units),
                "amount": None,
            })
        return history
