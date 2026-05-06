"""
JudgeAI CCMS — AWS Bedrock Client
Integrates with Claude via AWS Bedrock for structured judgment extraction.
Implements dual-run confidence scoring and chunked extraction for large PDFs.
"""

import json
import logging
import math
from typing import Dict, List, Optional
from datetime import datetime, timedelta
from app.config import settings
from app.extraction.prompt import EXTRACTION_PROMPT_V1

logger = logging.getLogger(__name__)

# Max characters per chunk for AI input (leaving room for the prompt itself)
MAX_CHUNK_CHARS = 45000
# Overlap between chunks to avoid losing context at boundaries
CHUNK_OVERLAP_CHARS = 2000


def _get_bedrock_client():
    """Create AWS Bedrock Runtime client."""
    import boto3

    kwargs = {
        "service_name": "bedrock-runtime",
        "region_name": settings.AWS_REGION,
    }

    # Use explicit credentials if provided, otherwise use default AWS credential chain
    if settings.AWS_ACCESS_KEY_ID and settings.AWS_SECRET_ACCESS_KEY:
        kwargs["aws_access_key_id"] = settings.AWS_ACCESS_KEY_ID
        kwargs["aws_secret_access_key"] = settings.AWS_SECRET_ACCESS_KEY

    return boto3.client(**kwargs)


def _invoke_model(client, text: str) -> Optional[Dict]:
    """
    Model-agnostic invocation via Bedrock Converse API.
    Works with Amazon Nova, Claude, Llama, and any Bedrock-supported model.
    Returns parsed JSON or None on failure.
    """
    try:
        response = client.converse(
            modelId=settings.BEDROCK_MODEL_ID,
            messages=[
                {
                    "role": "user",
                    "content": [
                        {"text": EXTRACTION_PROMPT_V1 + text}
                    ],
                }
            ],
            inferenceConfig={
                "maxTokens": 8192,
                "temperature": 0.1,  # Low temperature for consistent extraction
            },
        )

        # Converse API returns a standardized response format
        assistant_text = response["output"]["message"]["content"][0]["text"]

        # Parse JSON from response (handle markdown code blocks)
        json_text = assistant_text
        if "```json" in json_text:
            json_text = json_text.split("```json")[1].split("```")[0]
        elif "```" in json_text:
            json_text = json_text.split("```")[1].split("```")[0]

        return json.loads(json_text.strip())

    except json.JSONDecodeError as e:
        logger.error(f"Failed to parse model JSON response: {e}")
        logger.error(f"Raw response text: {assistant_text[:500]}")
        return None
    except Exception as e:
        logger.error(f"Bedrock invocation failed: {e}")
        return None


def _calculate_confidence(run1: Dict, run2: Dict) -> Dict:
    """
    Calculate confidence scores by comparing two extraction runs.
    Fields that agree between runs get higher confidence.
    """
    if not run1 or not run2:
        return run1 or run2 or {}

    result = json.loads(json.dumps(run1))  # Deep copy

    def compare_field(field_path: str, r1_val, r2_val):
        """Compare a single field between runs and adjust confidence."""
        if isinstance(r1_val, dict) and "value" in r1_val:
            if isinstance(r2_val, dict) and "value" in r2_val:
                if str(r1_val["value"]).strip().lower() == str(r2_val["value"]).strip().lower():
                    # Both runs agree — boost confidence
                    r1_val["confidence"] = min(1.0, (r1_val.get("confidence", 0.5) + 0.15))
                else:
                    # Runs disagree — reduce confidence
                    r1_val["confidence"] = max(0.1, (r1_val.get("confidence", 0.5) - 0.2))

    # Compare top-level fields
    for key in ["case_number", "case_title", "court", "date_of_order"]:
        if key in result and key in run2:
            compare_field(key, result[key], run2[key])

    # Compare parties
    if "parties" in result and "parties" in run2:
        for party_key in ["petitioner", "respondent"]:
            if party_key in result["parties"] and party_key in run2.get("parties", {}):
                compare_field(
                    f"parties.{party_key}",
                    result["parties"][party_key],
                    run2["parties"][party_key],
                )

    # Calculate overall confidence
    confidences = []
    for key in ["case_number", "case_title", "court", "date_of_order"]:
        if key in result and isinstance(result[key], dict):
            confidences.append(result[key].get("confidence", 0.5))

    for direction in result.get("key_directions", []):
        confidences.append(direction.get("confidence", 0.5))

    result["overall_confidence"] = round(
        sum(confidences) / max(len(confidences), 1), 2
    )

    return result


def _calculate_urgency(date_of_order_str: str) -> Dict:
    """
    Calculate appeal deadline and urgency flag.
    Indian HC standard: 90 days from date of order.
    """
    try:
        date_of_order = datetime.strptime(date_of_order_str, "%Y-%m-%d").date()
        appeal_deadline = date_of_order + timedelta(days=90)
        days_remaining = (appeal_deadline - datetime.now().date()).days

        if days_remaining <= 15:
            urgency = "urgent"
        elif days_remaining <= 30:
            urgency = "watch"
        else:
            urgency = "normal"

        return {
            "appeal_deadline": appeal_deadline.isoformat(),
            "urgency_flag": urgency,
            "days_remaining": days_remaining,
            "appeal_limitation_days": 90,
        }
    except (ValueError, TypeError):
        return {
            "appeal_deadline": None,
            "urgency_flag": "normal",
            "days_remaining": None,
            "appeal_limitation_days": 90,
        }


def _enrich_with_bboxes(extracted: Dict, pages_data: List[Dict]) -> Dict:
    """
    Map each extracted field's source_text back to bounding box coordinates.
    This enables source highlighting in the verification UI.
    """
    from app.intake.pdf_processor import find_text_bbox

    def add_bbox_to_field(field: Dict):
        if isinstance(field, dict) and "source_text" in field:
            bbox = find_text_bbox(pages_data, field["source_text"])
            if bbox:
                field["bbox"] = bbox

    # Top-level fields
    for key in ["case_number", "case_title", "court", "date_of_order"]:
        if key in extracted:
            add_bbox_to_field(extracted[key])

    # Parties
    if "parties" in extracted:
        for party_key in ["petitioner", "respondent"]:
            if party_key in extracted["parties"]:
                add_bbox_to_field(extracted["parties"][party_key])

    # Key directions
    for direction in extracted.get("key_directions", []):
        add_bbox_to_field(direction)

    return extracted


def _split_into_chunks(full_text: str) -> List[str]:
    """
    Split large text into overlapping chunks for processing.
    Each chunk stays under MAX_CHUNK_CHARS to fit model context limits.
    Chunks overlap by CHUNK_OVERLAP_CHARS to preserve cross-boundary context.
    """
    if len(full_text) <= MAX_CHUNK_CHARS:
        return [full_text]

    chunks = []
    start = 0
    while start < len(full_text):
        end = start + MAX_CHUNK_CHARS

        # Try to break at a page boundary ("--- PAGE") or paragraph break
        if end < len(full_text):
            # Look for a page marker within the last 3000 chars of the chunk
            search_region = full_text[max(start, end - 3000):end]
            page_break = search_region.rfind("--- PAGE")
            if page_break != -1:
                end = max(start, end - 3000) + page_break
            else:
                # Fall back to paragraph break
                newline_pos = full_text[end - 500:end].rfind("\n\n")
                if newline_pos != -1:
                    end = (end - 500) + newline_pos

        chunk_text = full_text[start:end]
        chunk_num = len(chunks) + 1
        total_est = math.ceil(len(full_text) / (MAX_CHUNK_CHARS - CHUNK_OVERLAP_CHARS))
        header = f"[CHUNK {chunk_num}/{total_est} — Extract ALL case details and key directions from this section]\n\n"
        chunks.append(header + chunk_text)

        # Advance with overlap
        start = end - CHUNK_OVERLAP_CHARS
        if start >= len(full_text):
            break

    logger.info(f"Split {len(full_text)} chars into {len(chunks)} chunks")
    return chunks


def _merge_extractions(extractions: List[Dict]) -> Dict:
    """
    Merge extraction results from multiple chunks into a single result.
    Strategy:
    - Case metadata (case_number, title, court, date): take from first chunk
      (this info is almost always in the first few pages)
    - Parties: take from first chunk
    - Key directions: collect from ALL chunks, deduplicate by direction text
    """
    if not extractions:
        return {}
    if len(extractions) == 1:
        return extractions[0]

    # Base result from first chunk (has case metadata)
    merged = json.loads(json.dumps(extractions[0]))  # Deep copy

    # Collect all key_directions from all chunks
    all_directions = []
    seen_directions = set()

    for extraction in extractions:
        for direction in extraction.get("key_directions", []):
            # Deduplicate by first 80 chars of direction text (normalized)
            dir_key = direction.get("direction", "")[:80].strip().lower()
            if dir_key and dir_key not in seen_directions:
                seen_directions.add(dir_key)
                all_directions.append(direction)

    merged["key_directions"] = all_directions
    logger.info(
        f"Merged {len(extractions)} chunk extractions → "
        f"{len(all_directions)} unique key directions"
    )
    return merged


async def extract_judgment_data(
    full_text: str,
    pages_data: List[Dict],
) -> Optional[Dict]:
    """
    Main extraction entry point.
    For large PDFs, splits text into chunks and merges results.
    Runs dual-pass for confidence scoring, calculates deadlines, maps bboxes.

    Returns:
        {
            "extracted_data": {...},  # Final enriched extraction
            "run_1": {...},           # First raw run (or merged)
            "run_2": {...},           # Second raw run (or merged)
            "overall_confidence": 0.93
        }
    """
    try:
        client = _get_bedrock_client()
        chunks = _split_into_chunks(full_text)
        is_chunked = len(chunks) > 1

        if is_chunked:
            logger.info(
                f"Large PDF detected ({len(full_text)} chars). "
                f"Processing in {len(chunks)} chunks..."
            )

        # --- Run 1: Primary extraction ---
        logger.info("Running extraction pass 1...")
        run_1_parts = []
        for i, chunk in enumerate(chunks):
            logger.info(f"  Pass 1 — chunk {i+1}/{len(chunks)}")
            result = _invoke_model(client, chunk)
            if result:
                run_1_parts.append(result)
            else:
                logger.warning(f"  Pass 1 — chunk {i+1} failed, skipping")

        if not run_1_parts:
            logger.error("Extraction run 1 failed — no chunks succeeded")
            return None

        run_1 = _merge_extractions(run_1_parts) if is_chunked else run_1_parts[0]

        # --- Run 2: Confidence comparison run ---
        logger.info("Running extraction pass 2...")
        run_2_parts = []
        for i, chunk in enumerate(chunks):
            logger.info(f"  Pass 2 — chunk {i+1}/{len(chunks)}")
            result = _invoke_model(client, chunk)
            if result:
                run_2_parts.append(result)

        run_2 = None
        if run_2_parts:
            run_2 = _merge_extractions(run_2_parts) if is_chunked else run_2_parts[0]

        # Calculate confidence via dual-run comparison
        if run_2:
            extracted = _calculate_confidence(run_1, run_2)
        else:
            extracted = run_1
            logger.warning("Run 2 failed, using single-run confidence")

        # Calculate appeal deadline and urgency
        date_of_order = extracted.get("date_of_order", {})
        if isinstance(date_of_order, dict):
            date_str = date_of_order.get("value", "")
        else:
            date_str = str(date_of_order)

        urgency_data = _calculate_urgency(date_str)
        extracted.update(urgency_data)

        # Enrich with bounding box coordinates for source highlighting
        extracted = _enrich_with_bboxes(extracted, pages_data)

        return {
            "extracted_data": extracted,
            "run_1": run_1,
            "run_2": run_2,
            "overall_confidence": extracted.get("overall_confidence", 0.0),
        }

    except Exception as e:
        logger.error(f"Extraction pipeline failed: {e}")
        return None
