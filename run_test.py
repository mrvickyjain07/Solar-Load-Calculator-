"""
Standalone pipeline test — no Streamlit, no browser.
Run: python run_test.py

Tests the full pipeline on Samplebill1.jpeg and prints the result.
"""
import sys
import os
import json
import traceback
from pathlib import Path

# Ensure project root is on path
ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))

SAMPLE = ROOT / "sample_bills" / "Samplebill1.jpeg"

print("\n" + "="*60)
print("  SOLAR LOAD CALCULATOR — STANDALONE PIPELINE TEST")
print("="*60)

# ── Load .env ───────────────────────────────────────────────
from dotenv import load_dotenv
load_dotenv(ROOT / ".env")
print(f"\n  .env loaded from: {ROOT / '.env'}")
print(f"  GEMINI_API_KEY set: {bool(os.getenv('GEMINI_API_KEY'))}")
print(f"  GEMINI_MODEL: {os.getenv('GEMINI_MODEL', 'NOT SET')}")
print(f"  Sample file exists: {SAMPLE.exists()} → {SAMPLE}")

if not SAMPLE.exists():
    print("\n  ❌ FATAL: Samplebill1.jpeg not found!")
    sys.exit(1)

print("\n" + "-"*60)
print("  Running pipeline...")
print("-"*60 + "\n")

try:
    from src.extraction.pipeline import ExtractionPipeline
    from src.validation.validators import validate_bill_data
    from src.excel.excel_writer import ExcelWriter

    pipeline = ExtractionPipeline()
    bill_data = pipeline.run_from_path(SAMPLE)

    print("\n" + "-"*60)
    print("  ✅ PIPELINE SUCCEEDED")
    print("-"*60)
    print(f"  consumer_name    : {bill_data.consumer_name!r}")
    print(f"  consumer_number  : {bill_data.consumer_number!r}")
    print(f"  meter_number     : {bill_data.meter_number!r}")
    print(f"  bill_date        : {bill_data.bill_date!r}")
    print(f"  due_date         : {bill_data.due_date!r}")
    print(f"  billing_month    : {bill_data.billing_month!r}")
    print(f"  units_consumed   : {bill_data.units_consumed}")
    print(f"  prev_reading     : {bill_data.previous_reading}")
    print(f"  curr_reading     : {bill_data.current_reading}")
    print(f"  bill_amount      : {bill_data.bill_amount}")
    print(f"  fixed_charges    : {bill_data.fixed_charges}")
    print(f"  sanctioned_load  : {bill_data.sanctioned_load!r}")
    print(f"  tariff_type      : {bill_data.tariff_type!r}")
    print(f"  confidence       : {bill_data.confidence.overall:.3f}")
    print(f"  extraction_method: {bill_data.extraction_method!r}")

    corrected, issues = validate_bill_data(bill_data)
    if issues:
        print(f"\n  ⚠️  Validation issues: {issues}")

    writer = ExcelWriter()
    out = writer.write(corrected, consumer_slot=1)
    print(f"\n  📊 Excel written → {out}")
    print("\n  ✅✅✅ END-TO-END TEST PASSED ✅✅✅\n")

except Exception as exc:
    print("\n" + "!"*60)
    print(f"  ❌ PIPELINE FAILED: {type(exc).__name__}")
    print(f"  Message: {exc}")
    print("\n  Full traceback:")
    print("!"*60)
    traceback.print_exc()
    print("!"*60)

    # Check debug artifacts
    debug_dir = ROOT / "debug"
    if debug_dir.exists():
        print(f"\n  Debug artifacts in {debug_dir}:")
        for f in sorted(debug_dir.iterdir()):
            print(f"    {f.name}  ({f.stat().st_size} bytes)")
        raw = debug_dir / "raw_response.txt"
        if raw.exists():
            text = raw.read_text(encoding="utf-8", errors="replace")
            print(f"\n  raw_response.txt (first 1000 chars):\n")
            print(text[:1000])
    sys.exit(1)
