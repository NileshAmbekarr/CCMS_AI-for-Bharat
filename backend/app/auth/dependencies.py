"""
JudgeAI CCMS — Auth Dependencies
FastAPI dependency injection for authentication and role-based access control.
"""

from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from typing import Optional, List
from app.database import get_db
from app.models import User
from app.auth.jwt_handler import decode_access_token

# HTTP Bearer token extractor
security = HTTPBearer()


class TokenData:
    """Decoded token data for the current authenticated user."""
    def __init__(self, user_id: str, username: str, role: str):
        self.user_id = user_id
        self.username = username
        self.role = role


async def get_current_user(
    credentials: HTTPAuthorizationCredentials = Depends(security),
) -> TokenData:
    """
    Validate JWT token and return current user data.
    Raises 401 if token is missing, invalid, or expired.
    """
    token = credentials.credentials
    payload = decode_access_token(token)

    if payload is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or expired authentication token",
            headers={"WWW-Authenticate": "Bearer"},
        )

    return TokenData(
        user_id=payload["sub"],
        username=payload["username"],
        role=payload["role"],
    )


def require_roles(allowed_roles: List[str]):
    """
    Dependency factory for role-based access control.
    
    Usage:
        @router.get("/admin", dependencies=[Depends(require_roles(["REVIEWER"]))])
        async def admin_endpoint():
            ...
    """
    async def role_checker(current_user: TokenData = Depends(get_current_user)):
        if current_user.role not in allowed_roles:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail=f"Access denied. Required role: {', '.join(allowed_roles)}. Your role: {current_user.role}",
            )
        return current_user
    return role_checker


# Convenience dependencies for common role checks
require_uploader = require_roles(["UPLOADER", "REVIEWER"])
require_reviewer = require_roles(["REVIEWER"])
require_viewer = require_roles(["VIEWER", "REVIEWER"])
