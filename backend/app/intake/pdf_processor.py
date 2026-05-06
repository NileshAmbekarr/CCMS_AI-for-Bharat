"""
JudgeAI CCMS — PDF Processor
Extracts text and bounding box coordinates from PDFs using PyMuPDF and Tesseract OCR.
This is the foundation of the source-highlighting feature.
"""

import fitz  # PyMuPDF
import os
import logging
from typing import Dict, List, Optional, Tuple

logger = logging.getLogger(__name__)


def detect_pdf_type(pdf_path: str) -> str:
    """
    Detect whether a PDF is digital (text-selectable) or scanned (image-based).
    
    Heuristic: If the first 3 pages have substantial extractable text,
    it's digital. Otherwise, it's scanned.
    """
    try:
        doc = fitz.open(pdf_path)
        total_text_length = 0
        pages_to_check = min(3, len(doc))

        for page_num in range(pages_to_check):
            page = doc[page_num]
            text = page.get_text("text")
            total_text_length += len(text.strip())

        doc.close()

        # If average text per page is > 100 chars, consider it digital
        avg_text = total_text_length / max(pages_to_check, 1)
        return "digital" if avg_text > 100 else "scanned"

    except Exception as e:
        logger.error(f"Error detecting PDF type: {e}")
        return "digital"  # Default to digital, will fail gracefully


def extract_text_digital(pdf_path: str) -> List[Dict]:
    """
    Extract text with bounding box coordinates from a digital PDF using PyMuPDF.
    
    Returns:
        List of dicts per page:
        {
            "page": 1,
            "text": "full page text",
            "width": 595.0,
            "height": 842.0,
            "blocks": [
                {
                    "text": "block text",
                    "bbox": {"x0": 72.0, "y0": 80.5, "x1": 523.0, "y1": 94.2},
                    "block_no": 0
                }
            ],
            "words": [
                {
                    "text": "word",
                    "bbox": {"x0": 72.0, "y0": 80.5, "x1": 110.0, "y1": 94.2},
                    "block_no": 0,
                    "line_no": 0,
                    "word_no": 0
                }
            ]
        }
    """
    doc = fitz.open(pdf_path)
    pages_data = []

    for page_num in range(len(doc)):
        page = doc[page_num]
        page_rect = page.rect

        # Extract text blocks with bounding boxes
        blocks = page.get_text("dict", flags=fitz.TEXTFLAGS_TEXT)["blocks"]
        block_data = []

        for block in blocks:
            if block.get("type") == 0:  # Text block
                block_text = ""
                for line in block.get("lines", []):
                    for span in line.get("spans", []):
                        block_text += span.get("text", "")
                    block_text += "\n"

                if block_text.strip():
                    block_data.append({
                        "text": block_text.strip(),
                        "bbox": {
                            "x0": round(block["bbox"][0], 2),
                            "y0": round(block["bbox"][1], 2),
                            "x1": round(block["bbox"][2], 2),
                            "y1": round(block["bbox"][3], 2),
                        },
                        "block_no": block.get("number", 0),
                    })

        # Extract words with bounding boxes (for fine-grained highlighting)
        words_raw = page.get_text("words")
        words_data = []
        for w in words_raw:
            words_data.append({
                "text": w[4],
                "bbox": {
                    "x0": round(w[0], 2),
                    "y0": round(w[1], 2),
                    "x1": round(w[2], 2),
                    "y1": round(w[3], 2),
                },
                "block_no": w[5],
                "line_no": w[6],
                "word_no": w[7],
            })

        pages_data.append({
            "page": page_num + 1,  # 1-indexed
            "text": page.get_text("text").strip(),
            "width": round(page_rect.width, 2),
            "height": round(page_rect.height, 2),
            "blocks": block_data,
            "words": words_data,
        })

    doc.close()
    return pages_data


def extract_text_ocr(pdf_path: str) -> List[Dict]:
    """
    Extract text from scanned PDF using Tesseract OCR.
    Falls back to basic extraction if Tesseract is not available.
    
    Returns same format as extract_text_digital for consistency.
    """
    try:
        import pytesseract
        from PIL import Image
        from app.config import settings

        # Configure Tesseract path
        if os.path.exists(settings.TESSERACT_CMD):
            pytesseract.pytesseract.tesseract_cmd = settings.TESSERACT_CMD

        doc = fitz.open(pdf_path)
        pages_data = []

        for page_num in range(len(doc)):
            page = doc[page_num]
            page_rect = page.rect

            # Render page to image at 300 DPI for OCR
            mat = fitz.Matrix(300 / 72, 300 / 72)
            pix = page.get_pixmap(matrix=mat)
            img = Image.frombytes("RGB", [pix.width, pix.height], pix.samples)

            # OCR with word-level bounding boxes
            ocr_data = pytesseract.image_to_data(img, output_type=pytesseract.Output.DICT)

            # Scale factors (OCR coords are at 300 DPI, PDF coords at 72 DPI)
            scale = 72 / 300

            words_data = []
            full_text_parts = []

            for i in range(len(ocr_data["text"])):
                word = ocr_data["text"][i].strip()
                if word and int(ocr_data["conf"][i]) > 30:  # confidence threshold
                    x0 = ocr_data["left"][i] * scale
                    y0 = ocr_data["top"][i] * scale
                    w = ocr_data["width"][i] * scale
                    h = ocr_data["height"][i] * scale

                    words_data.append({
                        "text": word,
                        "bbox": {
                            "x0": round(x0, 2),
                            "y0": round(y0, 2),
                            "x1": round(x0 + w, 2),
                            "y1": round(y0 + h, 2),
                        },
                        "block_no": ocr_data["block_num"][i],
                        "line_no": ocr_data["line_num"][i],
                        "word_no": ocr_data["word_num"][i],
                        "confidence": int(ocr_data["conf"][i]),
                    })
                    full_text_parts.append(word)

            pages_data.append({
                "page": page_num + 1,
                "text": " ".join(full_text_parts),
                "width": round(page_rect.width, 2),
                "height": round(page_rect.height, 2),
                "blocks": [],  # OCR doesn't give clean blocks
                "words": words_data,
            })

        doc.close()
        return pages_data

    except ImportError:
        logger.warning("Tesseract not available. Falling back to PyMuPDF extraction.")
        return extract_text_digital(pdf_path)
    except Exception as e:
        logger.error(f"OCR extraction failed: {e}. Falling back to PyMuPDF.")
        return extract_text_digital(pdf_path)


def extract_text(pdf_path: str) -> Tuple[str, List[Dict], int]:
    """
    Main extraction entry point.
    Detects PDF type and routes to appropriate extraction method.
    
    Returns:
        Tuple of (pdf_type, pages_data, total_pages)
    """
    pdf_type = detect_pdf_type(pdf_path)
    logger.info(f"PDF type detected: {pdf_type} for {pdf_path}")

    if pdf_type == "digital":
        pages_data = extract_text_digital(pdf_path)
    else:
        pages_data = extract_text_ocr(pdf_path)

    total_pages = len(pages_data)
    return pdf_type, pages_data, total_pages


def find_text_bbox(pages_data: List[Dict], search_text: str) -> Optional[Dict]:
    """
    Find the bounding box for a given text string across all pages.
    Used to map AI-extracted source_text back to PDF coordinates.
    
    Returns:
        Dict with page, x0, y0, x1, y1 or None if not found
    """
    if not search_text:
        return None

    search_lower = search_text.lower().strip()

    for page_data in pages_data:
        page_text_lower = page_data["text"].lower()

        if search_lower[:50] in page_text_lower:  # Check first 50 chars
            # Find the words that make up this text
            matching_words = []
            for word in page_data.get("words", []):
                if word["text"].lower() in search_lower:
                    matching_words.append(word)

            if matching_words:
                # Return bounding box encompassing all matching words
                x0 = min(w["bbox"]["x0"] for w in matching_words)
                y0 = min(w["bbox"]["y0"] for w in matching_words)
                x1 = max(w["bbox"]["x1"] for w in matching_words)
                y1 = max(w["bbox"]["y1"] for w in matching_words)

                return {
                    "page": page_data["page"],
                    "x0": round(x0, 2),
                    "y0": round(y0, 2),
                    "x1": round(x1, 2),
                    "y1": round(y1, 2),
                }

    return None
