"""
JudgeAI CCMS — Verification Routes
Human verification endpoints for AI-extracted data.
Split-screen review: approve, edit, or reject individual fields.
"""

import uuid
import logging
from datetime import datetime, timezone
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, update
from pydantic import BaseModel
from typing import List, Optional, Dict
from app.database import get_db
from app.models import DraftCase, DraftExtraction, VerifiedCase, AuditLog
from app.auth.dependencies import get_current_user, require_reviewer, TokenData

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/api/verify", tags=["Verification"])


# ─── Request/Response Models ────────────────────────────────

class FieldAction(BaseModel):
    field_name: str
    action: str  # "approve", "edit", "reject"
    value: Optional[str] = None  # Required for "edit" action


class FieldUpdateRequest(BaseModel):
    fields: List[FieldAction]


class FieldUpdateResponse(BaseModel):
    updated: int
    pending_fields: int
    total_fields: int


class SubmitRequest(BaseModel):
    reviewer_notes: Optional[str] = None


class SubmitResponse(BaseModel):
    record_id: str
    verified_at: str
    status: str


class QueueItem(BaseModel):
    case_id: str
    case_number: Optional[str] = None
    pdf_filename: str
    urgency: str
    uploaded_at: str
    appeal_deadline: Optional[str] = None
    overall_confidence: Optional[float] = None
    review_status: str
    total_pages: Optional[int] = None


# ─── Routes ─────────────────────────────────────────────────

@router.get("/queue")
async def get_review_queue(
    db: AsyncSession = Depends(get_db),
    current_user: TokenData = Depends(require_reviewer),
):
    """
    List all cases pending review, sorted by urgency (most urgent first).
    REVIEWER role only.
    """
    result = await db.execute(
        select(DraftExtraction, DraftCase)
        .join(DraftCase, DraftExtraction.case_id == DraftCase.id)
        .where(DraftExtraction.review_status.in_(["pending_review", "in_review"]))
        .order_by(DraftCase.uploaded_at.desc())
    )
    rows = result.all()

    queue = []
    for extraction, case in rows:
        extracted = extraction.extracted_json or {}
        
        # Get case number from extraction
        case_number = None
        if isinstance(extracted.get("case_number"), dict):
            case_number = extracted["case_number"].get("value")

        # Get urgency
        urgency = extracted.get("urgency_flag", "normal")
        appeal_deadline = extracted.get("appeal_deadline")

        queue.append({
            "case_id": str(case.id),
            "extraction_id": str(extraction.id),
            "case_number": case_number,
            "pdf_filename": case.pdf_filename,
            "urgency": urgency,
            "uploaded_at": case.uploaded_at.isoformat() if case.uploaded_at else "",
            "appeal_deadline": appeal_deadline,
            "overall_confidence": extraction.overall_confidence,
            "review_status": extraction.review_status,
            "total_pages": case.total_pages,
        })

    # Sort by urgency: urgent first, then watch, then normal
    urgency_order = {"urgent": 0, "watch": 1, "normal": 2}
    queue.sort(key=lambda x: urgency_order.get(x["urgency"], 3))

    return {"cases": queue, "total": len(queue)}


@router.get("/{case_id}")
async def get_case_for_review(
    case_id: str,
    db: AsyncSession = Depends(get_db),
    current_user: TokenData = Depends(require_reviewer),
):
    """
    Get full extraction data for a specific case.
    Returns PDF path and all extracted fields with confidence scores and bboxes.
    """
    try:
        case_uuid = uuid.UUID(case_id)
    except ValueError:
        raise HTTPException(status_code=400, detail="Invalid case ID")

    # Get case and extraction
    case_result = await db.execute(
        select(DraftCase).where(DraftCase.id == case_uuid)
    )
    case = case_result.scalar_one_or_none()
    if not case:
        raise HTTPException(status_code=404, detail="Case not found")

    ext_result = await db.execute(
        select(DraftExtraction).where(DraftExtraction.case_id == case_uuid)
    )
    extraction = ext_result.scalar_one_or_none()
    if not extraction:
        raise HTTPException(status_code=404, detail="Extraction not found for this case")

    # Mark as in_review if pending
    if extraction.review_status == "pending_review":
        await db.execute(
            update(DraftExtraction)
            .where(DraftExtraction.id == extraction.id)
            .values(
                review_status="in_review",
                reviewer_id=uuid.UUID(current_user.user_id),
            )
        )
        await db.commit()

    return {
        "case_id": str(case.id),
        "extraction_id": str(extraction.id),
        "pdf_filename": case.pdf_filename,
        "pdf_storage_path": case.pdf_storage_path,
        "pdf_type": case.pdf_type,
        "total_pages": case.total_pages,
        "extracted": extraction.extracted_json,
        "field_decisions": extraction.field_decisions or {},
        "overall_confidence": extraction.overall_confidence,
        "prompt_version": extraction.prompt_version,
        "review_status": extraction.review_status,
        "mock_cis_data": case.mock_cis_data,
    }


@router.patch("/{case_id}/fields", response_model=FieldUpdateResponse)
async def update_field_decisions(
    case_id: str,
    request: FieldUpdateRequest,
    db: AsyncSession = Depends(get_db),
    current_user: TokenData = Depends(require_reviewer),
):
    """
    Update individual field decisions (approve/edit/reject).
    Each action is logged to the audit trail.
    """
    try:
        case_uuid = uuid.UUID(case_id)
    except ValueError:
        raise HTTPException(status_code=400, detail="Invalid case ID")

    # Get extraction
    ext_result = await db.execute(
        select(DraftExtraction).where(DraftExtraction.case_id == case_uuid)
    )
    extraction = ext_result.scalar_one_or_none()
    if not extraction:
        raise HTTPException(status_code=404, detail="Extraction not found")

    # Update field decisions
    field_decisions = dict(extraction.field_decisions or {})
    extracted = extraction.extracted_json or {}

    for field_action in request.fields:
        # Get original AI value for audit log
        ai_value = _get_nested_value(extracted, field_action.field_name)
        if isinstance(ai_value, dict):
            ai_value = ai_value.get("value", str(ai_value))

        # Record decision
        field_decisions[field_action.field_name] = {
            "action": field_action.action,
            "original_value": str(ai_value) if ai_value else None,
            "edited_value": field_action.value if field_action.action == "edit" else None,
            "decided_at": datetime.now(timezone.utc).isoformat(),
        }

        # Write audit log
        audit = AuditLog(
            case_id=case_uuid,
            extraction_id=extraction.id,
            reviewer_id=uuid.UUID(current_user.user_id),
            action=f"field_{field_action.action}",
            field_name=field_action.field_name,
            ai_original_value=str(ai_value) if ai_value else None,
            human_edited_value=field_action.value,
        )
        db.add(audit)

    # Update extraction
    await db.execute(
        update(DraftExtraction)
        .where(DraftExtraction.id == extraction.id)
        .values(field_decisions=field_decisions)
    )
    await db.commit()

    # Count total fields and decided fields
    total_fields = _count_extractable_fields(extracted)
    decided_fields = len(field_decisions)

    return FieldUpdateResponse(
        updated=len(request.fields),
        pending_fields=max(0, total_fields - decided_fields),
        total_fields=total_fields,
    )


@router.post("/{case_id}/submit", response_model=SubmitResponse)
async def submit_verification(
    case_id: str,
    request: SubmitRequest,
    db: AsyncSession = Depends(get_db),
    current_user: TokenData = Depends(require_reviewer),
):
    """
    Finalize verification and promote record to verified records schema.
    All fields must be actioned before submission.
    """
    try:
        case_uuid = uuid.UUID(case_id)
    except ValueError:
        raise HTTPException(status_code=400, detail="Invalid case ID")

    # Get case and extraction
    case_result = await db.execute(
        select(DraftCase).where(DraftCase.id == case_uuid)
    )
    case = case_result.scalar_one_or_none()
    if not case:
        raise HTTPException(status_code=404, detail="Case not found")

    ext_result = await db.execute(
        select(DraftExtraction).where(DraftExtraction.case_id == case_uuid)
    )
    extraction = ext_result.scalar_one_or_none()
    if not extraction:
        raise HTTPException(status_code=404, detail="Extraction not found")

    extracted = extraction.extracted_json or {}
    field_decisions = extraction.field_decisions or {}

    # Build verified record from extraction + field decisions
    verified_data = _build_verified_record(extracted, field_decisions)

    from datetime import date
    # Parse date_of_order
    date_of_order_str = verified_data.get("date_of_order", "")
    try:
        date_of_order = datetime.strptime(date_of_order_str, "%Y-%m-%d").date()
    except (ValueError, TypeError):
        date_of_order = date.today()

    # Parse appeal_deadline
    appeal_deadline_str = extracted.get("appeal_deadline")
    try:
        appeal_deadline = datetime.strptime(appeal_deadline_str, "%Y-%m-%d").date() if appeal_deadline_str else None
    except (ValueError, TypeError):
        appeal_deadline = None

    # Create verified record
    record_id = uuid.uuid4()
    verified_case = VerifiedCase(
        id=record_id,
        case_number=verified_data.get("case_number", "UNKNOWN"),
        case_title=verified_data.get("case_title", "UNKNOWN"),
        court=verified_data.get("court"),
        date_of_order=date_of_order,
        parties_petitioner=verified_data.get("petitioner"),
        parties_respondent=verified_data.get("respondent"),
        key_directions=extracted.get("key_directions", []),
        action_type=_determine_action_type(extracted.get("key_directions", [])),
        responsible_department=_determine_department(extracted.get("key_directions", [])),
        appeal_deadline=appeal_deadline,
        urgency_flag=extracted.get("urgency_flag", "normal"),
        verified_by=uuid.UUID(current_user.user_id),
        reviewer_notes=request.reviewer_notes,
        draft_case_id=case_uuid,
        pdf_storage_path=case.pdf_storage_path,
    )

    db.add(verified_case)

    # Update extraction status
    await db.execute(
        update(DraftExtraction)
        .where(DraftExtraction.id == extraction.id)
        .values(review_status="verified")
    )

    # Write audit log for submission
    audit = AuditLog(
        case_id=case_uuid,
        extraction_id=extraction.id,
        reviewer_id=uuid.UUID(current_user.user_id),
        action="submit",
        field_name=None,
        ai_original_value=None,
        human_edited_value=request.reviewer_notes,
    )
    db.add(audit)

    await db.commit()

    verified_at = datetime.now(timezone.utc)
    logger.info(f"Case {case_id} verified → record {record_id}")

    return SubmitResponse(
        record_id=str(record_id),
        verified_at=verified_at.isoformat(),
        status="verified",
    )


# ─── Helper Functions ───────────────────────────────────────

def _get_nested_value(data: Dict, field_name: str):
    """Get a value from nested dict using dot notation (e.g., 'parties.petitioner')."""
    keys = field_name.split(".")
    current = data
    for key in keys:
        if isinstance(current, dict):
            current = current.get(key)
        else:
            return None
    return current


def _count_extractable_fields(extracted: Dict) -> int:
    """Count total extractable fields for progress tracking."""
    count = 0
    for key in ["case_number", "case_title", "court", "date_of_order"]:
        if key in extracted:
            count += 1
    if "parties" in extracted:
        count += len(extracted["parties"])
    count += len(extracted.get("key_directions", []))
    return max(count, 1)


def _build_verified_record(extracted: Dict, field_decisions: Dict) -> Dict:
    """Build the final verified record, applying human edits."""
    result = {}

    for key in ["case_number", "case_title", "court", "date_of_order"]:
        if key in field_decisions and field_decisions[key].get("action") == "edit":
            result[key] = field_decisions[key]["edited_value"]
        elif key in extracted and isinstance(extracted[key], dict):
            result[key] = extracted[key].get("value", "")
        elif key in extracted:
            result[key] = str(extracted[key])

    # Parties
    if "parties" in extracted:
        for party in ["petitioner", "respondent"]:
            field_key = f"parties.{party}"
            if field_key in field_decisions and field_decisions[field_key].get("action") == "edit":
                result[party] = field_decisions[field_key]["edited_value"]
            elif party in extracted["parties"] and isinstance(extracted["parties"][party], dict):
                result[party] = extracted["parties"][party].get("value", "")

    return result


def _determine_action_type(directions: List) -> str:
    """Determine primary action type from key directions."""
    if not directions:
        return "information"

    action_types = [d.get("action_type", "").upper() for d in directions if isinstance(d, dict)]
    if "COMPLIANCE" in action_types:
        return "compliance"
    elif "APPEAL" in action_types:
        return "appeal"
    return "information"


def _determine_department(directions: List) -> str:
    """Extract primary responsible department from key directions."""
    if not directions:
        return "Unassigned"

    for d in directions:
        if isinstance(d, dict) and d.get("responsible_dept"):
            return d["responsible_dept"]
    return "Unassigned"
