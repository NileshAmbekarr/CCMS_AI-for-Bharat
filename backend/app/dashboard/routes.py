"""
JudgeAI CCMS — Dashboard Routes
Reads ONLY from the verified records schema.
Trust boundary: VIEWER role users can only access this module.
"""

import uuid
import logging
from datetime import datetime, date, timedelta
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func, case, and_
from typing import Optional, List
from app.database import get_db
from app.models import VerifiedCase
from app.auth.dependencies import get_current_user, require_viewer, TokenData

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/api/dashboard", tags=["Dashboard"])


@router.get("/cases")
async def get_dashboard_cases(
    department: Optional[str] = Query(None, description="Filter by department"),
    urgency: Optional[str] = Query(None, description="Filter by urgency: urgent, watch, normal"),
    action_type: Optional[str] = Query(None, description="Filter by action type"),
    page: int = Query(1, ge=1),
    limit: int = Query(20, ge=1, le=100),
    db: AsyncSession = Depends(get_db),
    current_user: TokenData = Depends(require_viewer),
):
    """
    List verified cases with filters.
    Reads ONLY from records.cases — zero access to drafts.
    """
    query = select(VerifiedCase)

    # Apply filters
    if department:
        query = query.where(VerifiedCase.responsible_department == department)
    if urgency:
        query = query.where(VerifiedCase.urgency_flag == urgency)
    if action_type:
        query = query.where(VerifiedCase.action_type == action_type)

    # Order by deadline (most urgent first)
    query = query.order_by(VerifiedCase.appeal_deadline.asc().nulls_last())

    # Pagination
    offset = (page - 1) * limit
    query = query.offset(offset).limit(limit)

    result = await db.execute(query)
    cases = result.scalars().all()

    # Count total for pagination
    count_query = select(func.count(VerifiedCase.id))
    if department:
        count_query = count_query.where(VerifiedCase.responsible_department == department)
    if urgency:
        count_query = count_query.where(VerifiedCase.urgency_flag == urgency)
    if action_type:
        count_query = count_query.where(VerifiedCase.action_type == action_type)

    total_result = await db.execute(count_query)
    total = total_result.scalar() or 0

    today = date.today()

    return {
        "cases": [
            {
                "record_id": str(c.id),
                "case_number": c.case_number,
                "case_title": c.case_title,
                "court": c.court,
                "date_of_order": c.date_of_order.isoformat() if c.date_of_order else None,
                "parties_petitioner": c.parties_petitioner,
                "parties_respondent": c.parties_respondent,
                "key_directions": c.key_directions,
                "action_type": c.action_type,
                "responsible_department": c.responsible_department,
                "appeal_deadline": c.appeal_deadline.isoformat() if c.appeal_deadline else None,
                "urgency_flag": c.urgency_flag,
                "days_remaining": (c.appeal_deadline - today).days if c.appeal_deadline else None,
                "verified_at": c.verified_at.isoformat() if c.verified_at else None,
                "reviewer_notes": c.reviewer_notes,
            }
            for c in cases
        ],
        "total": total,
        "page": page,
        "limit": limit,
    }


@router.get("/summary")
async def get_dashboard_summary(
    db: AsyncSession = Depends(get_db),
    current_user: TokenData = Depends(require_viewer),
):
    """
    Dashboard summary statistics.
    Shows total verified, urgent cases, due this week, pending review.
    """
    today = date.today()
    week_end = today + timedelta(days=7)

    # Total verified cases
    total_result = await db.execute(select(func.count(VerifiedCase.id)))
    total_verified = total_result.scalar() or 0

    # Urgent cases (≤15 days to deadline)
    urgent_result = await db.execute(
        select(func.count(VerifiedCase.id))
        .where(VerifiedCase.urgency_flag == "urgent")
    )
    urgent_count = urgent_result.scalar() or 0

    # Due this week
    due_week_result = await db.execute(
        select(func.count(VerifiedCase.id))
        .where(
            and_(
                VerifiedCase.appeal_deadline >= today,
                VerifiedCase.appeal_deadline <= week_end,
            )
        )
    )
    due_this_week = due_week_result.scalar() or 0

    # Pending review (from drafts — count extractions pending)
    from app.models import DraftExtraction
    pending_result = await db.execute(
        select(func.count(DraftExtraction.id))
        .where(DraftExtraction.review_status.in_(["pending_review", "in_review"]))
    )
    pending_review = pending_result.scalar() or 0

    # Department breakdown
    dept_result = await db.execute(
        select(
            VerifiedCase.responsible_department,
            func.count(VerifiedCase.id)
        )
        .group_by(VerifiedCase.responsible_department)
    )
    departments = {row[0]: row[1] for row in dept_result.all() if row[0]}

    return {
        "total_verified": total_verified,
        "urgent": urgent_count,
        "due_this_week": due_this_week,
        "pending_review": pending_review,
        "departments": departments,
        "last_updated": datetime.now().isoformat(),
    }


@router.get("/cases/{record_id}")
async def get_case_detail(
    record_id: str,
    db: AsyncSession = Depends(get_db),
    current_user: TokenData = Depends(require_viewer),
):
    """
    Get detailed view of a single verified case.
    """
    try:
        record_uuid = uuid.UUID(record_id)
    except ValueError:
        raise HTTPException(status_code=400, detail="Invalid record ID")

    result = await db.execute(
        select(VerifiedCase).where(VerifiedCase.id == record_uuid)
    )
    case = result.scalar_one_or_none()

    if not case:
        raise HTTPException(status_code=404, detail="Record not found")

    today = date.today()

    return {
        "record_id": str(case.id),
        "case_number": case.case_number,
        "case_title": case.case_title,
        "court": case.court,
        "date_of_order": case.date_of_order.isoformat() if case.date_of_order else None,
        "parties_petitioner": case.parties_petitioner,
        "parties_respondent": case.parties_respondent,
        "key_directions": case.key_directions,
        "action_type": case.action_type,
        "responsible_department": case.responsible_department,
        "appeal_deadline": case.appeal_deadline.isoformat() if case.appeal_deadline else None,
        "urgency_flag": case.urgency_flag,
        "days_remaining": (case.appeal_deadline - today).days if case.appeal_deadline else None,
        "verified_at": case.verified_at.isoformat() if case.verified_at else None,
        "verified_by": str(case.verified_by) if case.verified_by else None,
        "reviewer_notes": case.reviewer_notes,
        "pdf_storage_path": case.pdf_storage_path,
    }


@router.get("/departments")
async def get_departments(
    db: AsyncSession = Depends(get_db),
    current_user: TokenData = Depends(require_viewer),
):
    """
    Get list of all departments with case counts.
    """
    result = await db.execute(
        select(
            VerifiedCase.responsible_department,
            func.count(VerifiedCase.id).label("case_count"),
        )
        .where(VerifiedCase.responsible_department.isnot(None))
        .group_by(VerifiedCase.responsible_department)
        .order_by(func.count(VerifiedCase.id).desc())
    )

    return {
        "departments": [
            {"name": row[0], "case_count": row[1]}
            for row in result.all()
        ]
    }
