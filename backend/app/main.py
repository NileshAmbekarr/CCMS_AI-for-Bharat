"""
JudgeAI CCMS — Main Application
AI-Assisted Court Judgment Processing System
FastAPI application with role-based access control and dual-schema trust boundary.
"""

import logging
import os
from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from app.config import settings
from app.database import check_db_health

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)-8s | %(name)s | %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S",
)
logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application startup and shutdown events."""
    logger.info("=" * 60)
    logger.info("  JudgeAI CCMS — Starting up...")
    logger.info("=" * 60)

    # Check database connectivity
    db_ok = await check_db_health()
    if db_ok:
        logger.info("✅ Database connection: OK")
    else:
        logger.warning("⚠️  Database connection: FAILED — check DATABASE_URL")

    # Ensure upload directory exists
    os.makedirs(settings.UPLOAD_DIR, exist_ok=True)
    logger.info(f"📁 Upload directory: {os.path.abspath(settings.UPLOAD_DIR)}")
    logger.info(f"🤖 Bedrock Model: {settings.BEDROCK_MODEL_ID}")
    logger.info(f"🌏 AWS Region: {settings.AWS_REGION}")
    logger.info("=" * 60)

    yield

    logger.info("JudgeAI CCMS — Shutting down...")


# Create FastAPI application
app = FastAPI(
    title="JudgeAI CCMS",
    description=(
        "AI-Assisted Court Judgment Processing System. "
        "Extracts structured action plans from High Court judgment PDFs, "
        "enforces mandatory human verification, and surfaces approved data "
        "to a department-wise compliance dashboard."
    ),
    version="1.0.0",
    lifespan=lifespan,
    docs_url="/docs",
    redoc_url="/redoc",
)

# CORS middleware — parse and clean origins from env var
_cors_origins = [o.strip() for o in settings.CORS_ORIGINS.split(",") if o.strip()]
logger.info(f"🌐 CORS allowed origins: {_cors_origins}")

app.add_middleware(
    CORSMiddleware,
    allow_origins=_cors_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Serve uploaded PDFs (for PDF.js viewer)
os.makedirs(settings.UPLOAD_DIR, exist_ok=True)
app.mount("/uploads", StaticFiles(directory=settings.UPLOAD_DIR), name="uploads")

# ─── Register Routers ───────────────────────────────────────

from app.auth.routes import router as auth_router
from app.intake.routes import router as intake_router
from app.verification.routes import router as verification_router
from app.dashboard.routes import router as dashboard_router
from app.mock_cis.routes import router as mock_cis_router

app.include_router(auth_router)
app.include_router(intake_router)
app.include_router(verification_router)
app.include_router(dashboard_router)
app.include_router(mock_cis_router)


# ─── Health Check ────────────────────────────────────────────

@app.get("/health", tags=["System"])
async def health_check():
    """System health check endpoint."""
    db_ok = await check_db_health()
    return {
        "status": "healthy" if db_ok else "degraded",
        "service": "JudgeAI CCMS",
        "version": "1.0.0",
        "database": "connected" if db_ok else "disconnected",
    }


@app.get("/", tags=["System"])
async def root():
    """API root — service info."""
    return {
        "service": "JudgeAI CCMS API",
        "version": "1.0.0",
        "docs": "/docs",
        "health": "/health",
    }
