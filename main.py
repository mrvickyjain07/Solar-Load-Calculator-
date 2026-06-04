"""
Entry point for Solar Load Calculator.
Run with: streamlit run main.py
"""
# hot-reload trigger: 2026-06-04T21:20-dark-theme

import sys
from pathlib import Path

# Ensure project root is on sys.path
sys.path.insert(0, str(Path(__file__).resolve().parent))

from src.ui.app import main

if __name__ == "__main__":
    main()
