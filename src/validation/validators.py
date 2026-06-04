"""
Field-level validators for extracted bill data.
Performs sanity checks, format normalization, and value consistency checks.
"""

from __future__ import annotations

import re
from datetime import datetime
from typing import List, Tuple

from src.extraction.schema import BillData, MonthlyReading
from src.utils.logger import get_logger

logger = get_logger(__name__)

ValidationIssue = Tuple[str, str]  # (field_name, issue_description)


def validate_bill_data(bill: BillData) -> Tuple[BillData, List[ValidationIssue]]:
    """
    Validate and normalize all fields in a BillData instance.

    Applies:
    - Date format normalization
    - Consumer number format check
    - Units vs reading consistency
    - Numeric sanity bounds
    - Monthly history deduplication

    Args:
        bill: Raw extracted BillData.

    Returns:
        Tuple of (corrected BillData, list of validation issues found).
    """
    issues: List[ValidationIssue] = []
    data = bill.model_dump()

    # 1. Consumer number — must be 10–14 digits
    cn = str(data.get("consumer_number", "")).strip()
    if cn and not re.fullmatch(r"\d{10,14}", cn):
        issues.append(("consumer_number", f"Unexpected format: '{cn}' (expected 10–14 digits)"))
        data["consumer_number"] = re.sub(r"\D", "", cn)  # strip non-digits

    # 2. Date format normalization (DD-MM-YYYY)
    for date_field in ("bill_date", "due_date"):
        normalized, issue = _normalize_date(str(data.get(date_field, "")))
        if issue:
            issues.append((date_field, issue))
        if normalized:
            data[date_field] = normalized

    # 3. Units consumed vs meter readings
    prev = float(data.get("previous_reading", 0) or 0)
    curr = float(data.get("current_reading", 0) or 0)
    units = float(data.get("units_consumed", 0) or 0)

    if prev > 0 and curr > 0 and curr > prev:
        calculated_units = curr - prev
        if units > 0 and abs(calculated_units - units) > 5:
            issues.append((
                "units_consumed",
                f"Possible mismatch: {curr} - {prev} = {calculated_units}, extracted = {units}",
            ))
            # Trust the reading difference over the extracted label
            if abs(calculated_units - units) > 20:
                data["units_consumed"] = calculated_units
                logger.warning("Corrected units_consumed to %.0f from readings", calculated_units)

    # 4. Sanctioned load kW bounds (MSEDCL: 0.5–100 kW for residential)
    kw = float(data.get("sanctioned_load_kw", 0) or 0)
    if kw > 0 and (kw < 0.1 or kw > 1000):
        issues.append(("sanctioned_load_kw", f"Unusual value: {kw} kW"))

    # 5. Bill amount sanity (₹10 – ₹1,00,000)
    amt = float(data.get("bill_amount", 0) or 0)
    if amt > 0 and (amt < 10 or amt > 100_000):
        issues.append(("bill_amount", f"Unusual amount: ₹{amt}"))

    # 6. Monthly history — deduplicate and sort chronologically
    history = data.get("monthly_history", [])
    if history:
        seen = set()
        deduped = []
        for entry in history:
            key = entry.get("month", "")
            if key and key not in seen:
                seen.add(key)
                deduped.append(entry)
        data["monthly_history"] = _sort_monthly_history(deduped)

    # 7. Consumer name — remove excessive whitespace
    name = str(data.get("consumer_name", "")).strip()
    data["consumer_name"] = re.sub(r"\s+", " ", name)

    # Rebuild BillData with corrected data
    try:
        corrected = BillData(**data)
    except Exception as exc:
        logger.error("Failed to rebuild BillData after validation: %s", exc)
        corrected = bill

    if issues:
        logger.warning("Validation found %d issue(s):", len(issues))
        for field, msg in issues:
            logger.warning("  [%s] %s", field, msg)
    else:
        logger.info("Validation passed — no issues found")

    return corrected, issues


def _normalize_date(raw: str) -> Tuple[str, str]:
    """
    Normalize date strings to DD-MM-YYYY.
    Handles formats: DD-MM-YYYY, DD/MM/YYYY, YYYY-MM-DD, DD.MM.YYYY.

    Returns:
        (normalized_date_str, issue_message_or_empty)
    """
    raw = raw.strip()
    if not raw:
        return "", ""

    formats = ["%d-%m-%Y", "%d/%m/%Y", "%Y-%m-%d", "%d.%m.%Y",
               "%d-%m-%y", "%d/%m/%y"]
    for fmt in formats:
        try:
            dt = datetime.strptime(raw, fmt)
            return dt.strftime("%d-%m-%Y"), ""
        except ValueError:
            continue

    return raw, f"Could not parse date '{raw}'"


def _sort_monthly_history(history: List[dict]) -> List[dict]:
    """Sort monthly history entries chronologically (oldest first)."""
    month_order = {
        "jan": 1, "feb": 2, "mar": 3, "apr": 4,
        "may": 5, "jun": 6, "jul": 7, "aug": 8,
        "sep": 9, "oct": 10, "nov": 11, "dec": 12,
    }

    def sort_key(entry: dict) -> Tuple[int, int]:
        month_str = str(entry.get("month", ""))
        parts = month_str.replace("-", " ").replace("–", " ").split()
        if len(parts) >= 2:
            abbr = parts[0].lower()[:3]
            try:
                year = int(parts[1])
            except ValueError:
                year = 0
            return (year, month_order.get(abbr, 0))
        return (0, 0)

    return sorted(history, key=sort_key)
