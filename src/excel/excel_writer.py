"""
Excel writer — populates the solar template with extracted bill data.
CRITICAL: Only writes to explicitly mapped INPUT cells.
NEVER touches formula cells (F20, J20, D22:J30, etc.)
"""

from __future__ import annotations

import json
from datetime import datetime
from pathlib import Path
from typing import Any, List, Optional, Set

import openpyxl
from openpyxl import Workbook
from openpyxl.worksheet.worksheet import Worksheet

from src.excel.template_loader import (
    SHEET_NAME,
    create_output_copy,
    get_active_sheet,
    load_template,
)
from src.extraction.schema import BillData, MonthlyReading
from src.utils.config import get_settings
from src.utils.logger import get_logger

logger = get_logger(__name__)

# ── Formula cells that must NEVER be overwritten ─────────────────────────────
PROTECTED_CELLS: Set[str] = {
    "F20", "J20",
    "D22", "E22", "F22", "G22", "H22", "I22", "J22",
    "D23", "H23", "D24", "H24", "D25", "H25", "D26", "H26",
    "D29", "D30",
}


class ExcelWriter:
    """
    Writes BillData to the solar calculation Excel template.
    Supports two consumer columns (D and H).
    Preserves all formula cells unconditionally.
    """

    def __init__(self) -> None:
        settings = get_settings()
        self._template_path = settings.template_abs
        self._mapping = self._load_mapping(settings.mapping_abs)
        logger.info("ExcelWriter initialized — template: %s", self._template_path)

    @staticmethod
    def _load_mapping(mapping_path: Path) -> dict:
        if not mapping_path.exists():
            logger.warning("mapping.json not found at %s, using defaults", mapping_path)
            return {}
        with open(mapping_path, encoding="utf-8") as f:
            return json.load(f)

    def write(
        self,
        bill_data: BillData,
        consumer_slot: int = 1,
        output_path: Optional[Path] = None,
    ) -> Path:
        """
        Populate the Excel template with extracted bill data.

        Args:
            bill_data: Validated BillData to write.
            consumer_slot: 1 for Consumer 1 (column D), 2 for Consumer 2 (column H).
            output_path: If provided, write to this path instead of auto-generated.

        Returns:
            Path to the written output file.
        """
        if consumer_slot not in (1, 2):
            raise ValueError("consumer_slot must be 1 or 2")

        # Create output copy from template
        if output_path is None:
            output_path = create_output_copy(
                self._template_path, bill_data.consumer_name
            )

        # Load the freshly-copied workbook (formulas intact)
        wb = openpyxl.load_workbook(str(output_path), data_only=False)
        ws = get_active_sheet(wb)

        col_key = f"consumer_{consumer_slot}"
        field_map = self._mapping.get(col_key, {})
        monthly_cfg = self._mapping.get("monthly_history", {})

        written = []
        skipped_protected = []

        # ── Write header fields ───────────────────────────────────────────────
        field_values = {
            "consumer_name": bill_data.consumer_name,
            "consumer_number": bill_data.consumer_number,
            "fixed_charges": bill_data.fixed_charges if bill_data.fixed_charges > 0 else None,
            "sanctioned_load": bill_data.sanctioned_load,
            "tariff_type": bill_data.tariff_type,
            "bill_amount": bill_data.bill_amount if bill_data.bill_amount > 0 else None,
        }

        for field, cell_addr in field_map.items():
            value = field_values.get(field)
            if value is None:
                continue
            if self._safe_write(ws, cell_addr, value):
                written.append(f"{cell_addr}={value!r}")
            else:
                skipped_protected.append(cell_addr)

        # ── Write monthly history ─────────────────────────────────────────────
        if bill_data.monthly_history and monthly_cfg:
            written.extend(
                self._write_monthly_history(ws, bill_data.monthly_history, consumer_slot, monthly_cfg)
            )

        # ── Save ──────────────────────────────────────────────────────────────
        wb.save(str(output_path))

        logger.info(
            "Excel written: %s | %d cells written, %d protected skipped",
            output_path.name, len(written), len(skipped_protected),
        )
        if skipped_protected:
            logger.debug("Protected cells skipped: %s", skipped_protected)

        return output_path

    def _write_monthly_history(
        self,
        ws: Worksheet,
        history: List[MonthlyReading],
        consumer_slot: int,
        cfg: dict,
    ) -> List[str]:
        """Write monthly units history into the table rows (9–20)."""
        written = []
        start_row = int(cfg.get("start_row", 9))
        end_row = int(cfg.get("end_row", 20))
        max_rows = end_row - start_row + 1  # 12

        # Take last max_rows months (most recent = row end_row)
        history_to_write = history[-max_rows:]

        units_col = cfg.get(f"consumer_{consumer_slot}_units_column", "D" if consumer_slot == 1 else "H")
        month_col = cfg.get(f"month_column_consumer_{consumer_slot}", "C" if consumer_slot == 1 else "G")

        for i, reading in enumerate(history_to_write):
            row = start_row + i
            if row > end_row:
                break

            # Write units
            units_cell = f"{units_col}{row}"
            if self._safe_write(ws, units_cell, reading.units):
                written.append(f"{units_cell}={reading.units}")

            # Write month date
            month_cell = f"{month_col}{row}"
            month_dt = _parse_month_to_date(reading.month)
            if month_dt and self._safe_write(ws, month_cell, month_dt):
                written.append(f"{month_cell}={reading.month}")

            # Write bill amount only for most recent row (E20/I20)
            if i == len(history_to_write) - 1 and reading.amount:
                amt_col = "E" if consumer_slot == 1 else "I"
                amt_cell = f"{amt_col}{row}"
                if self._safe_write(ws, amt_cell, reading.amount):
                    written.append(f"{amt_cell}={reading.amount}")

        logger.info(
            "Monthly history: wrote %d months to rows %d–%d (col %s)",
            len(history_to_write), start_row, start_row + len(history_to_write) - 1, units_col,
        )
        return written

    def _safe_write(self, ws: Worksheet, cell_addr: str, value: Any) -> bool:
        """
        Write value to cell only if it is not a protected formula cell.

        Returns:
            True if written, False if protected.
        """
        if cell_addr.upper() in PROTECTED_CELLS:
            logger.debug("Skipping protected formula cell: %s", cell_addr)
            return False
        # Check if cell currently contains a formula
        cell = ws[cell_addr]
        if isinstance(cell.value, str) and cell.value.startswith("="):
            logger.warning(
                "Cell %s contains formula '%s' — skipping write", cell_addr, cell.value[:40]
            )
            return False
        cell.value = value
        return True


def _parse_month_to_date(month_str: str) -> Optional[datetime]:
    """Parse 'Jan-2026' / 'January-2026' to datetime for Excel date cell."""
    formats = ["%b-%Y", "%B-%Y", "%b %Y", "%B %Y"]
    for fmt in formats:
        try:
            return datetime.strptime(month_str.strip(), fmt)
        except ValueError:
            continue
    return None
