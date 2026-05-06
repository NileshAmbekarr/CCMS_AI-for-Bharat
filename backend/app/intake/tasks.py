"""
JudgeAI CCMS — Background Tasks
Async PDF processing pipeline: text extraction → AI extraction.
Uses FastAPI BackgroundTasks + PostgreSQL as the job queue.
"""

import logging
import uuid
from sqlalchemy import update
from sqlalchemy.ext.asyncio import AsyncSession
from app.database import async_session_maker
from app.intake.pdf_processor import extract_text
from app.models import DraftCase, DraftExtraction

logger = logging.getLogger(__name__)


async def process_pdf_pipeline(case_id: str, pdf_path: str):
    """
    Full background pipeline for a single PDF:
    1. Extract text with bounding boxes (PyMuPDF / Tesseract)
    2. Store extracted text in drafts.cases
    3. Trigger AI extraction via AWS Bedrock
    4. Store extraction result in drafts.extractions
    
    This runs as a FastAPI BackgroundTask — non-blocking.
    """
    logger.info(f"Starting PDF pipeline for case {case_id}")

    async with async_session_maker() as db:
        try:
            # Step 1: Update status to extracting_text
            await db.execute(
                update(DraftCase)
                .where(DraftCase.id == uuid.UUID(case_id))
                .values(processing_status="extracting_text")
            )
            await db.commit()

            # Step 2: Extract text with bounding boxes
            logger.info(f"Extracting text from PDF: {pdf_path}")
            pdf_type, pages_data, total_pages = extract_text(pdf_path)

            # Step 3: Store extracted text
            await db.execute(
                update(DraftCase)
                .where(DraftCase.id == uuid.UUID(case_id))
                .values(
                    pdf_type=pdf_type,
                    raw_text_json=pages_data,
                    total_pages=total_pages,
                    processing_status="text_extracted",
                )
            )
            await db.commit()
            logger.info(f"Text extracted: {total_pages} pages, type: {pdf_type}")

            # Step 4: Trigger AI extraction
            await db.execute(
                update(DraftCase)
                .where(DraftCase.id == uuid.UUID(case_id))
                .values(processing_status="ai_processing")
            )
            await db.commit()

            # Combine all page texts for AI
            full_text = "\n\n".join(
                f"--- PAGE {p['page']} ---\n{p['text']}" for p in pages_data
            )

            # Run AI extraction
            from app.extraction.bedrock_client import extract_judgment_data
            extraction_result = await extract_judgment_data(full_text, pages_data)

            if extraction_result:
                # Store extraction in drafts.extractions
                from app.config import settings
                extraction = DraftExtraction(
                    id=uuid.uuid4(),
                    case_id=uuid.UUID(case_id),
                    extracted_json=extraction_result.get("extracted_data", {}),
                    prompt_version=settings.EXTRACTION_PROMPT_VERSION,
                    extraction_run_1=extraction_result.get("run_1"),
                    extraction_run_2=extraction_result.get("run_2"),
                    overall_confidence=extraction_result.get("overall_confidence", 0.0),
                    review_status="pending_review",
                )
                db.add(extraction)

                await db.execute(
                    update(DraftCase)
                    .where(DraftCase.id == uuid.UUID(case_id))
                    .values(processing_status="extracted")
                )
                await db.commit()
                logger.info(f"AI extraction complete for case {case_id}")
            else:
                raise Exception("AI extraction returned empty result")

        except Exception as e:
            logger.error(f"Pipeline failed for case {case_id}: {e}")
            await db.rollback()
            async with async_session_maker() as error_db:
                await error_db.execute(
                    update(DraftCase)
                    .where(DraftCase.id == uuid.UUID(case_id))
                    .values(
                        processing_status="extraction_failed",
                        error_message=str(e)[:500],
                    )
                )
                await error_db.commit()
