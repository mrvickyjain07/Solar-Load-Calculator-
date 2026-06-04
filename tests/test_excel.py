"""Unit tests for Excel writer — formula preservation is critical."""

import shutil
import tempfile
from pathlib import Path

import openpyxl
import pytest

from src.extraction.schema import BillData, ConfidenceScores, MonthlyReading


TEMPLATE_PATH = Path(__file__).resolve().parent.parent / "templates" / "template.xlsx"
FORMULA_CELLS = ["F20", "J20", "D22", "E22", "F22", "H22", "I22", "J22",
                 "D23", "H23", "D24", "H24", "D25", "H25", "D26", "H26"]


def make_sample_bill() -> BillData:
    return BillData(
        consumer_name="TEST CONSUMER",
        consumer_number="439320095567",
        meter_number="08201154836",
        bill_date="10-01-2026",
        due_date="30-01-2026",
        billing_month="January-2026",
        units_consumed=25,
        previous_reading=33674,
        current_reading=33699,
        bill_amount=320.45,
        fixed_charges=130.0,
        sanctioned_load="3.30 KW",
        sanctioned_load_kw=3.30,
        tariff_type="90/LT I Res 1-Phase",
        address="SHIWAJI NAGAR H.NO.214 TUMSAR 441912",
        monthly_history=[
            MonthlyReading(month="Feb-2025", units=99.0),
            MonthlyReading(month="Mar-2025", units=151.0),
            MonthlyReading(month="Apr-2025", units=258.0),
            MonthlyReading(month="May-2025", units=208.0),
            MonthlyReading(month="Jun-2025", units=262.0),
            MonthlyReading(month="Jul-2025", units=96.0),
            MonthlyReading(month="Aug-2025", units=86.0),
            MonthlyReading(month="Sep-2025", units=157.0),
            MonthlyReading(month="Oct-2025", units=380.0),
            MonthlyReading(month="Nov-2025", units=146.0),
            MonthlyReading(month="Dec-2025", units=121.0),
            MonthlyReading(month="Jan-2026", units=25.0, amount=320.45),
        ],
        confidence=ConfidenceScores(
            consumer_name=0.95, consumer_number=0.98,
            units_consumed=0.98, bill_amount=0.98,
            monthly_history=0.92,
        ),
    )


@pytest.mark.skipif(not TEMPLATE_PATH.exists(), reason="template.xlsx not found")
class TestExcelWriter:
    def test_write_creates_output_file(self, tmp_path):
        """Writer should create an output .xlsx file."""
        from src.excel.excel_writer import ExcelWriter

        writer = ExcelWriter()
        bill = make_sample_bill()
        out_path = writer.write(bill, consumer_slot=1)

        assert out_path.exists(), f"Output file not created: {out_path}"
        assert out_path.suffix == ".xlsx"

    def test_formula_cells_preserved(self, tmp_path):
        """Formula cells must not be overwritten."""
        from src.excel.excel_writer import ExcelWriter

        writer = ExcelWriter()
        bill = make_sample_bill()
        out_path = writer.write(bill, consumer_slot=1)

        wb = openpyxl.load_workbook(str(out_path), data_only=False)
        ws = wb.active

        for cell_addr in FORMULA_CELLS:
            cell = ws[cell_addr]
            val = cell.value
            assert isinstance(val, str) and val.startswith("="), (
                f"Formula in {cell_addr} was overwritten! Got: {val!r}"
            )

    def test_consumer_name_written(self):
        """Consumer name should appear in D1."""
        from src.excel.excel_writer import ExcelWriter

        writer = ExcelWriter()
        bill = make_sample_bill()
        out_path = writer.write(bill, consumer_slot=1)

        wb = openpyxl.load_workbook(str(out_path), data_only=False)
        ws = wb.active
        assert ws["D1"].value == "TEST CONSUMER", f"Got: {ws['D1'].value!r}"

    def test_units_written_to_last_row(self):
        """Latest month units should appear in D20 for consumer 1."""
        from src.excel.excel_writer import ExcelWriter

        writer = ExcelWriter()
        bill = make_sample_bill()
        out_path = writer.write(bill, consumer_slot=1)

        wb = openpyxl.load_workbook(str(out_path), data_only=False)
        ws = wb.active
        assert ws["D20"].value == 25.0, f"Got D20={ws['D20'].value!r}"

    def test_consumer_2_uses_column_h(self):
        """Consumer 2 writes to column H."""
        from src.excel.excel_writer import ExcelWriter

        writer = ExcelWriter()
        bill = make_sample_bill()
        bill = bill.model_copy(update={"consumer_name": "CONSUMER TWO"})
        out_path = writer.write(bill, consumer_slot=2)

        wb = openpyxl.load_workbook(str(out_path), data_only=False)
        ws = wb.active
        assert ws["H1"].value == "CONSUMER TWO", f"Got H1={ws['H1'].value!r}"


class TestExcelWriterSafe:
    """Tests that run without requiring template.xlsx."""

    def test_protected_cells_set_is_correct(self):
        from src.excel.excel_writer import PROTECTED_CELLS
        assert "F20" in PROTECTED_CELLS
        assert "J20" in PROTECTED_CELLS
        assert "D22" in PROTECTED_CELLS

    def test_parse_month_to_date(self):
        from src.excel.excel_writer import _parse_month_to_date
        dt = _parse_month_to_date("Jan-2026")
        assert dt is not None
        assert dt.month == 1
        assert dt.year == 2026

    def test_parse_month_none_for_invalid(self):
        from src.excel.excel_writer import _parse_month_to_date
        dt = _parse_month_to_date("INVALID")
        assert dt is None
