"""
JudgeAI CCMS — Auth Routes
POST /api/auth/login — Exchange credentials for JWT token.
"""

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from pydantic import BaseModel
from app.database import get_db
from app.models import User
from app.auth.jwt_handler import verify_password, create_access_token

router = APIRouter(prefix="/api/auth", tags=["Authentication"])


class LoginRequest(BaseModel):
    username: str
    password: str


class LoginResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    role: str
    username: str
    full_name: str
    expires_in: int  # seconds


class UserInfo(BaseModel):
    id: str
    username: str
    full_name: str
    role: str


@router.post("/login", response_model=LoginResponse)
async def login(request: LoginRequest, db: AsyncSession = Depends(get_db)):
    """
    Authenticate user and return JWT token.
    
    Prototype users (seeded):
    - uploader1 / upload123 (UPLOADER role)
    - reviewer1 / review123 (REVIEWER role)  
    - viewer1 / view123 (VIEWER role)
    """
    # Find user by username
    result = await db.execute(
        select(User).where(User.username == request.username)
    )
    user = result.scalar_one_or_none()

    if not user or not verify_password(request.password, user.password_hash):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid username or password",
        )

    # Create JWT token
    from app.config import settings
    token = create_access_token(
        user_id=str(user.id),
        username=user.username,
        role=user.role,
    )

    return LoginResponse(
        access_token=token,
        role=user.role,
        username=user.username,
        full_name=user.full_name,
        expires_in=settings.JWT_EXPIRY_HOURS * 3600,
    )
