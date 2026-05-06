"""
JudgeAI CCMS — Intake Routes
PDF upload and processing status endpoints.
"""

import os
import uuid
import logging
from fastapi import APIRouter, Depends, HTTPException, UploadFile, File, Form, BackgroundTasks, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from pydantic import BaseModel
from typing import Optional, List
from app.database import get_db
from app.models import DraftCase
from app.auth.dependencies import get_current_user, require_uploader, TokenData
from app.intake.tasks import process_pdf_pipeline
from app.config import settings

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/api/intake", tags=["PDF Intake"])


class UploadResponse(BaseModel):
    job_id: str
    status: str
    estimated_seconds: int


class StatusResponse(BaseModel):
    job_id: str
    status: str
    case_id: Optional[str] = None
    pdf_type: Optional[str] = None
    total_pages: Optional[int] = None
    error_message: Optional[str] = None


@router.post("/upload", response_model=UploadResponse)
async def upload_pdf(
    background_tasks: BackgroundTasks,
    file: UploadFile = File(...),
    case_number: Optional[str] = Form(None),
    db: AsyncSession = Depends(get_db),
    current_user: TokenData = Depends(require_uploader),
):
    """
    Upload a PDF judgment for processing.
    Returns immediately with a job_id — processing happens in background.
    
    Roles: UPLOADER, REVIEWER
    """
    # Validate file type
    if not file.filename or not file.filename.lower().endswith(".pdf"):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Only PDF files are accepted",
        )

    # Validate file size
    content = await file.read()
    size_mb = len(content) / (1024 * 1024)
    if size_mb > settings.MAX_UPLOAD_SIZE_MB:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"File exceeds maximum size of {settings.MAX_UPLOAD_SIZE_MB}MB",
        )

    # Save file to disk
    case_id = uuid.uuid4()
    safe_filename = f"{case_id}_{file.filename}"
    file_path = os.path.join(settings.UPLOAD_DIR, safe_filename)
    
    os.makedirs(settings.UPLOAD_DIR, exist_ok=True)
    with open(file_path, "wb") as f:
        f.write(content)

    # Create draft case record
    draft_case = DraftCase(
        id=case_id,
        pdf_filename=file.filename,
        pdf_storage_path=file_path,
        uploaded_by=uuid.UUID(current_user.user_id),
        processing_status="queued",
    )

    # If case number provided, fetch mock CIS data
    mock_cis_data = None
    if case_number:
        from app.mock_cis.routes import get_mock_case_data
        mock_cis_data = get_mock_case_data(case_number)
        draft_case.mock_cis_data = mock_cis_data

    db.add(draft_case)
    await db.commit()

    # Start background processing
    background_tasks.add_task(process_pdf_pipeline, str(case_id), file_path)

    logger.info(f"PDF uploaded: {file.filename} → case_id={case_id}")

    return UploadResponse(
        job_id=str(case_id),
        status="queued",
        estimated_seconds=30,
    )


@router.get("/status/{job_id}", response_model=StatusResponse)
async def get_processing_status(
    job_id: str,
    db: AsyncSession = Depends(get_db),
    current_user: TokenData = Depends(get_current_user),
):
    """
    Poll the processing status of an uploaded PDF.
    """
    try:
        case_uuid = uuid.UUID(job_id)
    except ValueError:
        raise HTTPException(status_code=400, detail="Invalid job ID format")

    result = await db.execute(
        select(DraftCase).where(DraftCase.id == case_uuid)
    )
    case = result.scalar_one_or_none()

    if not case:
        raise HTTPException(status_code=404, detail="Job not found")

    return StatusResponse(
        job_id=str(case.id),
        status=case.processing_status,
        case_id=str(case.id) if case.processing_status == "extracted" else None,
        pdf_type=case.pdf_type,
        total_pages=case.total_pages,
        error_message=case.error_message,
    )


@router.get("/cases", response_model=List[dict])
async def list_uploaded_cases(
    db: AsyncSession = Depends(get_db),
    current_user: TokenData = Depends(require_uploader),
):
    """
    List all uploaded cases for the current user.
    """
    result = await db.execute(
        select(DraftCase)
        .where(DraftCase.uploaded_by == uuid.UUID(current_user.user_id))
        .order_by(DraftCase.uploaded_at.desc())
    )
    cases = result.scalars().all()

    return [
        {
            "id": str(c.id),
            "pdf_filename": c.pdf_filename,
            "pdf_type": c.pdf_type,
            "total_pages": c.total_pages,
            "processing_status": c.processing_status,
            "uploaded_at": c.uploaded_at.isoformat() if c.uploaded_at else None,
            "error_message": c.error_message,
        }
        for c in cases
    ]
