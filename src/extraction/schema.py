"""
Pydantic schema for extracted electricity bill data.
All 14 required fields + per-field confidence scores.
"""

from datetime import date
from typing import Dict, List, Optional

from pydantic import BaseModel, Field, field_validator


class MonthlyReading(BaseModel):
    """A single month's electricity reading entry."""
    month: str = Field(..., description="Month label, e.g. 'Jan-2026'")
    units: float = Field(..., ge=0, description="Units consumed that month")
    amount: Optional[float] = Field(None, ge=0, description="Bill amount for that month")


class ConfidenceScores(BaseModel):
    """Per-field confidence scores (0.0–1.0)."""
    consumer_name: float = Field(0.0, ge=0.0, le=1.0)
    consumer_number: float = Field(0.0, ge=0.0, le=1.0)
    bill_date: float = Field(0.0, ge=0.0, le=1.0)
    due_date: float = Field(0.0, ge=0.0, le=1.0)
    units_consumed: float = Field(0.0, ge=0.0, le=1.0)
    sanctioned_load: float = Field(0.0, ge=0.0, le=1.0)
    tariff_type: float = Field(0.0, ge=0.0, le=1.0)
    meter_number: float = Field(0.0, ge=0.0, le=1.0)
    bill_amount: float = Field(0.0, ge=0.0, le=1.0)
    address: float = Field(0.0, ge=0.0, le=1.0)
    billing_month: float = Field(0.0, ge=0.0, le=1.0)
    current_reading: float = Field(0.0, ge=0.0, le=1.0)
    previous_reading: float = Field(0.0, ge=0.0, le=1.0)
    monthly_history: float = Field(0.0, ge=0.0, le=1.0)

    @property
    def overall(self) -> float:
        """Overall confidence score — mean of all individual scores."""
        values = [
            self.consumer_name, self.consumer_number, self.bill_date,
            self.due_date, self.units_consumed, self.sanctioned_load,
            self.tariff_type, self.meter_number, self.bill_amount,
            self.address, self.billing_month, self.current_reading,
            self.previous_reading, self.monthly_history,
        ]
        non_zero = [v for v in values if v > 0]
        return round(sum(non_zero) / len(non_zero), 3) if non_zero else 0.0


class BillData(BaseModel):
    """
    Structured representation of an extracted electricity bill.
    Maps directly to the Excel template cell layout.
    """

    # Core identification
    consumer_name: str = Field("", description="Consumer / account holder name")
    consumer_number: str = Field("", description="Consumer account number")
    meter_number: str = Field("", description="Meter serial number")

    # Billing details
    bill_date: str = Field("", description="Bill generation date (DD-MM-YYYY)")
    due_date: str = Field("", description="Payment due date (DD-MM-YYYY)")
    billing_month: str = Field("", description="Month the bill covers (e.g. January-2026)")

    # Consumption
    units_consumed: float = Field(0.0, ge=0, description="Total units consumed this month")
    previous_reading: float = Field(0.0, ge=0, description="Previous meter reading")
    current_reading: float = Field(0.0, ge=0, description="Current meter reading")

    # Financial
    bill_amount: float = Field(0.0, ge=0, description="Total payable bill amount (₹)")
    fixed_charges: float = Field(0.0, ge=0, description="Fixed / minimum charges (₹)")

    # Technical
    sanctioned_load: str = Field("", description="Sanctioned load, e.g. '1.00 KW' or '3.30 KW'")
    sanctioned_load_kw: float = Field(0.0, ge=0, description="Sanctioned load in kW (numeric)")
    tariff_type: str = Field("", description="Tariff category, e.g. '90/LT I Res 1-Phase'")
    address: str = Field("", description="Consumer address")

    # Monthly history (up to 12 months, most-recent-last)
    monthly_history: List[MonthlyReading] = Field(
        default_factory=list,
        description="Monthly units and amounts from bill history table",
    )

    # Confidence scores
    confidence: ConfidenceScores = Field(
        default_factory=ConfidenceScores,
        description="Per-field extraction confidence scores",
    )

    # Metadata
    extraction_method: str = Field("gemini", description="gemini | ocr | manual")
    source_filename: str = Field("", description="Original uploaded filename")

    @field_validator("sanctioned_load_kw", mode="before")
    @classmethod
    def parse_sanctioned_load_kw(cls, v: object) -> float:
        """Extract numeric kW value from string like '3.30 KW'."""
        if isinstance(v, (int, float)):
            return float(v)
        if isinstance(v, str):
            import re
            match = re.search(r"(\d+\.?\d*)", v)
            if match:
                return float(match.group(1))
        return 0.0

    def to_display_dict(self) -> Dict[str, str]:
        """Return human-readable field → value mapping for UI display."""
        return {
            "Consumer Name": self.consumer_name,
            "Consumer Number": self.consumer_number,
            "Meter Number": self.meter_number,
            "Bill Date": self.bill_date,
            "Due Date": self.due_date,
            "Billing Month": self.billing_month,
            "Units Consumed": str(self.units_consumed),
            "Previous Reading": str(self.previous_reading),
            "Current Reading": str(self.current_reading),
            "Bill Amount (₹)": str(self.bill_amount),
            "Fixed Charges (₹)": str(self.fixed_charges),
            "Sanctioned Load": self.sanctioned_load,
            "Tariff Type": self.tariff_type,
            "Address": self.address,
        }

    def confidence_display(self) -> Dict[str, float]:
        """Return field → confidence mapping for UI display."""
        c = self.confidence
        return {
            "Consumer Name": c.consumer_name,
            "Consumer Number": c.consumer_number,
            "Bill Date": c.bill_date,
            "Due Date": c.due_date,
            "Units Consumed": c.units_consumed,
            "Sanctioned Load": c.sanctioned_load,
            "Tariff Type": c.tariff_type,
            "Meter Number": c.meter_number,
            "Bill Amount": c.bill_amount,
            "Address": c.address,
            "Billing Month": c.billing_month,
            "Current Reading": c.current_reading,
            "Previous Reading": c.previous_reading,
            "Monthly History": c.monthly_history,
        }
