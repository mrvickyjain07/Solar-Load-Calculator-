"""
OpenCV-based image preprocessing for electricity bill images.
Applies grayscale, denoising, deskewing, and adaptive thresholding
to improve OCR and Vision API accuracy on low-quality scans.
"""

from __future__ import annotations

import io
from typing import Tuple

import cv2
import numpy as np
from PIL import Image

from src.utils.logger import get_logger

logger = get_logger(__name__)


def pil_to_cv2(image: Image.Image) -> np.ndarray:
    """Convert a PIL Image to an OpenCV BGR array."""
    rgb = np.array(image.convert("RGB"))
    return cv2.cvtColor(rgb, cv2.COLOR_RGB2BGR)


def cv2_to_pil(arr: np.ndarray) -> Image.Image:
    """Convert an OpenCV BGR array to a PIL Image."""
    rgb = cv2.cvtColor(arr, cv2.COLOR_BGR2RGB)
    return Image.fromarray(rgb)


def preprocess_image(image: Image.Image, *, for_ocr: bool = False) -> Image.Image:
    """
    Full preprocessing pipeline for electricity bill images.

    Steps:
    1. Upscale if small (ensures text is at least ~30px tall)
    2. Deskew
    3. If OCR: Grayscale, denoise, adaptive threshold.
       If Vision: Preserve color to not destroy text readability.

    Args:
        image: Input PIL Image (any mode).
        for_ocr: If True, output is binarised for Tesseract.
                 If False, output is clean RGB for Vision API.

    Returns:
        Preprocessed PIL Image.
    """
    logger.debug("Preprocessing image: size=%s, mode=%s", image.size, image.mode)

    img = pil_to_cv2(image)

    # 1. Upscale if too small (min dimension < 1000px)
    h, w = img.shape[:2]
    if min(h, w) < 1000:
        scale = 1000 / min(h, w)
        img = cv2.resize(img, None, fx=scale, fy=scale, interpolation=cv2.INTER_CUBIC)
        logger.debug("Upscaled by %.2fx to %s", scale, img.shape[:2][::-1])

    # 2. Deskew
    gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
    angle = _get_skew_angle(gray)
    if abs(angle) >= 0.5:
        img = _rotate_image(img, angle)
        gray = _rotate_image(gray, angle)

    # 3. Output
    if for_ocr:
        # Denoise and threshold
        denoised = cv2.fastNlMeansDenoising(gray, h=10, templateWindowSize=7, searchWindowSize=21)
        result = cv2.adaptiveThreshold(
            denoised, 255,
            cv2.ADAPTIVE_THRESH_GAUSSIAN_C,
            cv2.THRESH_BINARY, 31, 10,
        )
        out = Image.fromarray(result)
    else:
        # Vision API prefers clean color images
        out = cv2_to_pil(img)

    logger.debug("Preprocessing complete: output size=%s", out.size)
    return out

def _get_skew_angle(gray: np.ndarray) -> float:
    """Detect skew angle using Hough transform."""
    edges = cv2.Canny(gray, 50, 150, apertureSize=3)
    lines = cv2.HoughLinesP(edges, 1, np.pi / 180, threshold=100, minLineLength=100, maxLineGap=10)
    if lines is None:
        return 0.0

    angles = []
    for line in lines:
        x1, y1, x2, y2 = line[0]
        if x2 != x1:
            angle = np.degrees(np.arctan2(y2 - y1, x2 - x1))
            if abs(angle) < 45:  # Ignore near-vertical lines
                angles.append(angle)

    if not angles:
        return 0.0

    return float(np.median(angles))

def _rotate_image(img: np.ndarray, angle: float) -> np.ndarray:
    """Rotate the image around its center."""
    logger.debug("Correcting skew of %.2f°", angle)
    h, w = img.shape[:2]
    center = (w // 2, h // 2)
    M = cv2.getRotationMatrix2D(center, angle, 1.0)
    
    # If image is grayscale or color, warpAffine works the same
    # But borderValue defaults to 0 (black). We can use BORDER_REPLICATE
    rotated = cv2.warpAffine(img, M, (w, h), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)
    return rotated




def image_to_bytes(image: Image.Image, fmt: str = "JPEG", quality: int = 90) -> bytes:
    """Encode a PIL Image to bytes for API transmission."""
    buf = io.BytesIO()
    image.save(buf, format=fmt, quality=quality)
    return buf.getvalue()
