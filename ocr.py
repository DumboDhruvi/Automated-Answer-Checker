"""OCR.Space PDF text extraction decoupled from Streamlit UI."""

from __future__ import annotations

import logging
import os
import tempfile
from typing import BinaryIO

import requests

logger = logging.getLogger(__name__)

OCR_API_URL = "https://api.ocr.space/parse/image"
MAX_IMAGE_BYTES = 1024 * 1024  # 1 MB OCR.Space free-tier limit
DEFAULT_TIMEOUT_SECONDS = 30


def _ensure_api_key(api_key: str | None) -> str:
    resolved = (api_key or os.environ.get("OCR_SPACE_API_KEY", "")).strip()
    if not resolved:
        raise ValueError(
            "OCR.Space API key is missing. Set OCR_SPACE_API_KEY or pass api_key explicitly."
        )
    return resolved


def _ocr_image_file(image_path: str, api_key: str, timeout: int = DEFAULT_TIMEOUT_SECONDS) -> str:
    with open(image_path, "rb") as image_file:
        response = requests.post(
            OCR_API_URL,
            files={"image": image_file},
            data={"apikey": api_key, "OCREngine": 2, "isTable": True},
            timeout=timeout,
        )
    response.raise_for_status()
    result = response.json()
    parsed = result.get("ParsedResults") or []
    if not parsed:
        error_msg = result.get("ErrorMessage") or "No parsed results returned"
        raise RuntimeError(f"OCR.Space failed: {error_msg}")
    return str(parsed[0].get("ParsedText", ""))


def pdf_to_text_with_ocr(
    pdf_path: str,
    api_key: str | None = None,
    output_folder: str = "output",
    dpi: int = 150,
    delete_after_use: bool = True,
) -> str:
    """Convert a PDF file path to images and extract text via OCR.Space."""
    from pdf2image import convert_from_path  # type: ignore[import-not-found]

    resolved_key = _ensure_api_key(api_key)
    os.makedirs(output_folder, exist_ok=True)
    images = convert_from_path(pdf_path, dpi=dpi)
    extracted_parts: list[str] = []
    image_paths: list[str] = []

    try:
        for idx, img in enumerate(images, start=1):
            image_path = os.path.join(output_folder, f"page_{idx}.jpg")
            img.save(image_path, "JPEG", quality=90)
            image_paths.append(image_path)

            file_size = os.path.getsize(image_path)
            if file_size > MAX_IMAGE_BYTES:
                raise ValueError(
                    f"Page {idx} image exceeds 1 MB ({file_size / 1024:.1f} KB). Lower the DPI."
                )
            extracted_parts.append(_ocr_image_file(image_path, resolved_key))
    finally:
        if delete_after_use:
            for path in image_paths:
                if os.path.exists(path):
                    os.remove(path)

    return "\n".join(extracted_parts)


def pdf_obj_to_text_with_ocr(
    pdf_file: BinaryIO,
    api_key: str | None = None,
    dpi: int = 100,
    delete_after_use: bool = True,
) -> str:
    """Convert an uploaded PDF byte stream to text via OCR.Space."""
    from pdf2image import convert_from_bytes  # type: ignore[import-not-found]

    resolved_key = _ensure_api_key(api_key)
    pdf_file.seek(0)
    images = convert_from_bytes(pdf_file.read(), dpi=dpi)
    extracted_parts: list[str] = []
    temp_files: list[str] = []

    try:
        for idx, img in enumerate(images, start=1):
            with tempfile.NamedTemporaryFile(suffix=".jpg", delete=False) as temp_image:
                img.save(temp_image.name, "JPEG", quality=90)
                temp_files.append(temp_image.name)

            try:
                text = _ocr_image_file(temp_files[-1], resolved_key)
                extracted_parts.append(f"Page {idx}: {text}")
            except (requests.RequestException, RuntimeError) as exc:
                logger.warning("OCR failed for page %d: %s", idx, exc)
                extracted_parts.append(f"[Error: OCR failed for page {idx} - {exc}]")
    finally:
        if delete_after_use:
            for path in temp_files:
                if os.path.exists(path):
                    os.remove(path)

    return "\n".join(extracted_parts)
