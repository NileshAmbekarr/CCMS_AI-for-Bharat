"""
JudgeAI CCMS — Application Configuration
Loads environment variables with validation and defaults.
"""

from pydantic_settings import BaseSettings
from typing import Optional
import os


class Settings(BaseSettings):
    """Application settings loaded from environment variables."""

    # Database - Supabase PostgreSQL
    DATABASE_URL: str = "postgresql+asyncpg://postgres:postgres@localhost:5432/judgeai"
    DATABASE_URL_SYNC: str = "postgresql://postgres:postgres@localhost:5432/judgeai"

    # JWT Authentication
    JWT_SECRET_KEY: str = "dev-secret-key-change-in-production"
    JWT_ALGORITHM: str = "HS256"
    JWT_EXPIRY_HOURS: int = 8

    # AWS Bedrock
    AWS_REGION: str = "ap-south-1"
    AWS_ACCESS_KEY_ID: Optional[str] = None
    AWS_SECRET_ACCESS_KEY: Optional[str] = None
    BEDROCK_MODEL_ID: str = "anthropic.claude-3-5-sonnet-20241022-v2:0"

    # App Settings
    UPLOAD_DIR: str = "./uploads"
    MAX_UPLOAD_SIZE_MB: int = 50
    CORS_ORIGINS: str = "http://localhost:3000"

    # Tesseract OCR
    TESSERACT_CMD: str = "/usr/bin/tesseract"  # Linux/Docker default; override in .env for Windows

    # Extraction Prompt Version
    EXTRACTION_PROMPT_VERSION: str = "v1.0.0"

    # Mock extraction mode (for testing without Bedrock)
    USE_MOCK_EXTRACTION: bool = False

    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"
        case_sensitive = True


settings = Settings()

# Ensure upload directory exists
os.makedirs(settings.UPLOAD_DIR, exist_ok=True)
