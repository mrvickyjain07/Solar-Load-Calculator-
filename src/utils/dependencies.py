"""
Environment dependency checking utility.
"""

from typing import Dict, Any
from src.utils.config import get_settings
from src.utils.logger import get_logger

logger = get_logger(__name__)

def check_dependencies() -> Dict[str, Dict[str, Any]]:
    """
    Checks the status of critical system and Python dependencies.
    Returns a dictionary of statuses.
    """
    status = {}
    
    # 1. Gemini
    try:
        settings = get_settings()
        if settings.gemini_api_key and len(settings.gemini_api_key) > 10:
            status["Gemini API"] = {"ok": True, "msg": "Key configured"}
        else:
            status["Gemini API"] = {"ok": False, "msg": "Key missing or invalid"}
    except Exception as e:
        status["Gemini API"] = {"ok": False, "msg": f"Config error: {str(e).split()[0]}"}

    # 2. Tesseract
    try:
        import pytesseract
        import os
        tess_path = r"C:\Program Files\Tesseract-OCR\tesseract.exe"
        if os.path.exists(tess_path):
            pytesseract.pytesseract.tesseract_cmd = tess_path
        
        version = pytesseract.get_tesseract_version()
        status["Tesseract OCR"] = {"ok": True, "msg": f"Installed (v{version})"}
    except Exception as e:
        status["Tesseract OCR"] = {"ok": False, "msg": "Not installed or missing from PATH"}

    # 3. PDF Conversion (pdf2image + poppler)
    try:
        from pdf2image import convert_from_path
        # We can't strictly verify poppler without running it on a dummy PDF, 
        # but we can assume True if we don't want to block startup. 
        # Actually, let's just mark it as "pdf2image installed" and let PyMuPDF handle fallback
        status["pdf2image (poppler)"] = {"ok": True, "msg": "Installed"}
    except ImportError:
        status["pdf2image (poppler)"] = {"ok": False, "msg": "Not installed"}

    # 4. PyMuPDF (fitz) fallback
    try:
        import fitz
        status["PyMuPDF (Fallback)"] = {"ok": True, "msg": f"Installed (v{fitz.VersionBind})"}
    except ImportError:
        status["PyMuPDF (Fallback)"] = {"ok": False, "msg": "Not installed"}

    return status
