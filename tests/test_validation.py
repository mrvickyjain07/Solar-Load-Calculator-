"""Unit tests for validation layer."""

import pytest
from src.extraction.schema import BillData, MonthlyReading
from src.validation.validators import validate_bill_data, _normalize_date, _sort_monthly_history


class TestDateNormalization:
    def test_dd_mm_yyyy(self):
        normalized, issue = _normalize_date("10-01-2026")
        assert normalized == "10-01-2026"
        assert issue == ""

    def test_dd_slash_mm_yyyy(self):
        normalized, issue = _normalize_date("10/01/2026")
        assert normalized == "10-01-2026"

    def test_yyyy_mm_dd(self):
        normalized, issue = _normalize_date("2026-01-10")
        assert normalized == "10-01-2026"

    def test_invalid_date(self):
        _, issue = _normalize_date("not-a-date")
        assert issue != ""

    def test_empty_date(self):
        normalized, issue = _normalize_date("")
        assert normalized == ""
        assert issue == ""


class TestMonthlyHistorySort:
    def test_sorts_chronologically(self):
        unsorted = [
            {"month": "Mar-2025", "units": 151.0},
            {"month": "Jan-2025", "units": 99.0},
            {"month": "Dec-2025", "units": 121.0},
        ]
        result = _sort_monthly_history(unsorted)
        assert result[0]["month"] == "Jan-2025"
        assert result[-1]["month"] == "Dec-2025"

    def test_handles_cross_year(self):
        history = [
            {"month": "Dec-2025", "units": 35.0},
            {"month": "Jan-2026", "units": 137.0},
        ]
        result = _sort_monthly_history(history)
        assert result[0]["month"] == "Dec-2025"
        assert result[1]["month"] == "Jan-2026"


class TestValidateBillData:
    def test_consumer_number_strip_non_digits(self):
        bill = BillData(consumer_number="439320-095567")
        corrected, issues = validate_bill_data(bill)
        assert corrected.consumer_number == "439320095567"

    def test_units_mismatch_corrected(self):
        """When readings disagree strongly with units, correct from readings."""
        bill = BillData(
            units_consumed=50,  # wrong
            current_reading=18429,
            previous_reading=18292,  # difference = 137
        )
        corrected, issues = validate_bill_data(bill)
        # Should have flagged a mismatch
        assert any("units_consumed" in field for field, _ in issues)
        # Correction applied (137 vs 50 > 20 difference)
        assert corrected.units_consumed == 137.0

    def test_valid_data_no_issues(self):
        bill = BillData(
            consumer_name="RANJANA KHOBRAGADE",
            consumer_number="439322232375",
            bill_date="10-01-2026",
            due_date="30-01-2026",
            units_consumed=137,
            current_reading=18429,
            previous_reading=18292,
            bill_amount=3440.0,
            sanctioned_load_kw=1.0,
        )
        corrected, issues = validate_bill_data(bill)
        # No issues expected
        assert len(issues) == 0

    def test_extra_whitespace_in_name_cleaned(self):
        bill = BillData(consumer_name="  RANJANA   KHOBRAGADE  ")
        corrected, _ = validate_bill_data(bill)
        assert corrected.consumer_name == "RANJANA KHOBRAGADE"
