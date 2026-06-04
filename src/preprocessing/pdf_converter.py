"""
PDF to PIL Image converter using pdf2image.
Falls back to direct PIL open for image files.
"""

from __future__ import annotations

from pathlib import Path
from typing import List

from PIL import Image

from src.utils.logger import get_logger

logger = get_logger(__name__)


def pdf_to_images(pdf_path: Path, dpi: int = 200) -> List[Image.Image]:
    """
    Convert a PDF file to a list of PIL Images (one per page).

    Args:
        pdf_path: Path to the PDF file.
        dpi: Render resolution in DPI. Higher = better quality, slower.

    Returns:
        List of PIL Images (RGB), one per page.

    Raises:
        RuntimeError: If both pdf2image and PyMuPDF fail.
        FileNotFoundError: If pdf_path does not exist.
    """
    if not pdf_path.exists():
        raise FileNotFoundError(f"PDF not found: {pdf_path}")

    # Try pdf2image first
    try:
        from pdf2image import convert_from_path  # type: ignore
        logger.info("Converting PDF to images using pdf2image: %s (DPI=%d)", pdf_path.name, dpi)
        images = convert_from_path(str(pdf_path), dpi=dpi)
        logger.info("Converted %d page(s) from %s", len(images), pdf_path.name)
        return images
    except Exception as e:
        logger.warning("pdf2image failed (error: %s). Trying PyMuPDF fallback...", str(e).split('\n')[0])
        try:
            import fitz  # type: ignore
            logger.info("Converting PDF to images using PyMuPDF: %s (DPI=%d)", pdf_path.name, dpi)
            doc = fitz.open(str(pdf_path))
            images = []
            zoom = dpi / 72.0
            mat = fitz.Matrix(zoom, zoom)
            for page in doc:
                pix = page.get_pixmap(matrix=mat, alpha=False)
                # Convert to PIL Image
                mode = "RGB"
                img = Image.frombytes(mode, [pix.width, pix.height], pix.samples)
                images.append(img)
            doc.close()
            logger.info("Converted %d page(s) from %s via PyMuPDF", len(images), pdf_path.name)
            return images
        except ImportError as fitz_e:
            raise ImportError(
                "PDF conversion failed. pdf2image is failing (likely missing poppler), "
                "and PyMuPDF (fitz) is not installed. Please install PyMuPDF."
            ) from fitz_e
        except Exception as fitz_e:
            raise RuntimeError(f"PDF conversion failed with both pdf2image and PyMuPDF. Details: {fitz_e}") from fitz_e


def load_image_file(file_path: Path) -> List[Image.Image]:
    """
    Load an image file (JPEG/PNG/WEBP/BMP/TIFF) as a list containing one PIL Image.

    Args:
        file_path: Path to the image file.

    Returns:
        Single-element list containing the PIL Image.
    """
    if not file_path.exists():
        raise FileNotFoundError(f"Image not found: {file_path}")

    logger.info("Loading image: %s", file_path.name)
    img = Image.open(file_path).convert("RGB")
    return [img]


def load_any_bill(file_path: Path, dpi: int = 200) -> List[Image.Image]:
    """
    Auto-detect file type and return list of PIL Images.

    Supports: .pdf, .jpg, .jpeg, .png, .webp, .bmp, .tiff

    Args:
        file_path: Path to the bill file.
        dpi: DPI for PDF conversion.

    Returns:
        List of PIL Images.
    """
    suffix = file_path.suffix.lower()
    if suffix == ".pdf":
        return pdf_to_images(file_path, dpi=dpi)
    elif suffix in {".jpg", ".jpeg", ".png", ".webp", ".bmp", ".tiff", ".tif"}:
        return load_image_file(file_path)
    else:
        raise ValueError(f"Unsupported file type: {suffix}. Supported: pdf, jpg, png, webp, bmp, tiff")


def bytes_to_images(file_bytes: bytes, filename: str, dpi: int = 200) -> List[Image.Image]:
    """
    Convert raw bytes (from Streamlit uploader) to list of PIL Images.

    Args:
        file_bytes: Raw file bytes.
        filename: Original filename (used to detect type).
        dpi: DPI for PDF conversion.

    Returns:
        List of PIL Images.
    """
    import io
    import tempfile

    suffix = Path(filename).suffix.lower()

    if suffix == ".pdf":
        # pdf2image needs a file path, write to temp
        with tempfile.NamedTemporaryFile(suffix=".pdf", delete=False) as tmp:
            tmp.write(file_bytes)
            tmp_path = Path(tmp.name)
        try:
            return pdf_to_images(tmp_path, dpi=dpi)
        finally:
            tmp_path.unlink(missing_ok=True)
    else:
        img = Image.open(io.BytesIO(file_bytes)).convert("RGB")
        return [img]
