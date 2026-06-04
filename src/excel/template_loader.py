"""
Excel template loader.
Opens the template with openpyxl (data_only=False to preserve formulas)
and creates a working copy in the output directory.
"""

from __future__ import annotations

import shutil
from datetime import datetime
from pathlib import Path

import openpyxl
from openpyxl import Workbook
from openpyxl.worksheet.worksheet import Worksheet

from src.utils.config import get_settings
from src.utils.logger import get_logger

logger = get_logger(__name__)

SHEET_NAME = "Pranay HOME"


def load_template(template_path: Path) -> Workbook:
    """
    Open the Excel template preserving all formulas.

    Args:
        template_path: Path to the .xlsx template file.

    Returns:
        openpyxl Workbook with formulas intact (data_only=False).

    Raises:
        FileNotFoundError: If template does not exist.
        ValueError: If expected sheet is not found.
    """
    if not template_path.exists():
        raise FileNotFoundError(
            f"Template not found: {template_path}\n"
            "Please copy template.xlsx to the templates/ folder."
        )

    logger.info("Loading template: %s", template_path)
    wb = openpyxl.load_workbook(str(template_path), data_only=False)

    if SHEET_NAME not in wb.sheetnames:
        logger.warning(
            "Expected sheet '%s' not found. Available sheets: %s",
            SHEET_NAME,
            wb.sheetnames,
        )
    else:
        logger.info("Template loaded — sheet '%s' confirmed", SHEET_NAME)

    return wb


def create_output_copy(source_path: Path, consumer_name: str = "") -> Path:
    """
    Copy the template to the output directory with a timestamped filename.

    Args:
        source_path: Path to the source template file.
        consumer_name: Consumer name for filename slug.

    Returns:
        Path to the newly created output file.
    """
    settings = get_settings()
    output_dir = settings.output_abs

    ts = datetime.now().strftime("%Y%m%d_%H%M%S")
    slug = _slugify(consumer_name) if consumer_name else "bill"
    filename = f"solar_{slug}_{ts}.xlsx"
    dest = output_dir / filename

    shutil.copy2(str(source_path), str(dest))
    logger.info("Created output copy: %s", dest)
    return dest


def get_active_sheet(wb: Workbook) -> Worksheet:
    """Return the primary working sheet."""
    if SHEET_NAME in wb.sheetnames:
        return wb[SHEET_NAME]
    return wb.active


def _slugify(text: str) -> str:
    """Convert text to a safe filename slug."""
    import re
    text = text.lower().strip()
    text = re.sub(r"[^\w\s-]", "", text)
    text = re.sub(r"[\s_-]+", "_", text)
    return text[:30]
