"""Unit tests for extraction schema and pipeline."""

import pytest
from src.extraction.schema import BillData, ConfidenceScores, MonthlyReading


class TestConfidenceScores:
    def test_overall_mean(self):
        c = ConfidenceScores(
            consumer_name=0.9,
            consumer_number=0.8,
            bill_date=0.7,
            due_date=0.0,  # not extracted
        )
        # overall should be mean of non-zero values
        assert c.overall > 0

    def test_all_zero_overall(self):
        c = ConfidenceScores()
        assert c.overall == 0.0


class TestBillData:
    def test_default_empty(self):
        bill = BillData()
        assert bill.consumer_name == ""
        assert bill.units_consumed == 0.0
        assert bill.monthly_history == []

    def test_sanctioned_load_kw_from_string(self):
        bill = BillData(sanctioned_load_kw="3.30 KW")
        assert bill.sanctioned_load_kw == 3.30

    def test_to_display_dict_has_all_fields(self):
        bill = BillData(
            consumer_name="Test User",
            consumer_number="439320095567",
            units_consumed=137,
            bill_amount=3440.0,
        )
        display = bill.to_display_dict()
        assert "Consumer Name" in display
        assert display["Consumer Name"] == "Test User"
        assert "Units Consumed" in display

    def test_monthly_reading(self):
        reading = MonthlyReading(month="Jan-2026", units=137.0, amount=3440.0)
        assert reading.month == "Jan-2026"
        assert reading.units == 137.0

    def test_monthly_reading_no_amount(self):
        reading = MonthlyReading(month="Dec-2025", units=35.0, amount=None)
        assert reading.amount is None

    def test_full_bill_data(self):
        """Test a realistic MSEDCL bill data instance."""
        bill = BillData(
            consumer_name="RANJANA MADHUSHAM KHOBRAGADE",
            consumer_number="439322232375",
            meter_number="08203561050",
            bill_date="10-01-2026",
            due_date="30-01-2026",
            billing_month="January-2026",
            units_consumed=137,
            previous_reading=18292,
            current_reading=18429,
            bill_amount=3440.0,
            fixed_charges=130.0,
            sanctioned_load="1.00 KW",
            sanctioned_load_kw=1.0,
            tariff_type="90/LT I Res 1-Phase",
            address="214/1 SHIVAJI NAGAR 441912",
            monthly_history=[
                MonthlyReading(month="Dec-2025", units=35.0),
                MonthlyReading(month="Jan-2026", units=137.0, amount=3440.0),
            ],
            confidence=ConfidenceScores(
                consumer_name=0.95,
                consumer_number=0.98,
                units_consumed=0.98,
                bill_amount=0.98,
            ),
        )
        assert bill.consumer_name == "RANJANA MADHUSHAM KHOBRAGADE"
        assert bill.units_consumed == 137
        assert len(bill.monthly_history) == 2
        assert bill.confidence.overall > 0
