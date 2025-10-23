"""Authentication API endpoints."""

from typing import Optional
from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel, EmailStr, Field
from sqlalchemy.ext.asyncio import AsyncSession
from app.core.database import get_db
from app.core.rbac import get_current_user
from app.core.rate_limit import check_rate_limit, RATE_LIMITS
from app.models import User, RoleEnum
from app.services.auth_service import AuthService
import logging

logger = logging.getLogger(__name__)

router = APIRouter()


class RegisterRequest(BaseModel):
    """User registration request."""
    email: EmailStr
    username: str = Field(..., min_length=3, max_length=50)
    password: str = Field(..., min_length=8)
    full_name: Optional[str] = None


class LoginRequest(BaseModel):
    """User login request."""
    email: EmailStr
    password: str


class TokenResponse(BaseModel):
    """Token response."""
    access_token: str
    refresh_token: str
    token_type: str = "bearer"


class UserResponse(BaseModel):
    """User response."""
    id: str
    email: str
    username: str
    full_name: Optional[str]
    role: RoleEnum
    is_active: bool
    
    class Config:
        from_attributes = True


@router.post("/register", response_model=TokenResponse)
async def register(
    request: RegisterRequest,
    db: AsyncSession = Depends(get_db),
):
    """
    Register a new user.
    
    Args:
        request: Registration request
        db: Database session
        
    Returns:
        Access and refresh tokens
    """
    # Check rate limit
    is_allowed, rate_limit_info = check_rate_limit(
        f"register:{request.email}",
        **RATE_LIMITS["auth"]
    )
    if not is_allowed:
        raise HTTPException(
            status_code=status.HTTP_429_TOO_MANY_REQUESTS,
            detail="Too many registration attempts",
            headers={"Retry-After": str(rate_limit_info["reset"])},
        )
    
    try:
        user, access_token, refresh_token = await AuthService.register_user(
            db=db,
            email=request.email,
            username=request.username,
            password=request.password,
            full_name=request.full_name,
        )
        
        return TokenResponse(
            access_token=access_token,
            refresh_token=refresh_token,
        )
    
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e),
        )
    except Exception as e:
        logger.error(f"Registration error: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Registration failed",
        )


@router.post("/login", response_model=TokenResponse)
async def login(
    request: LoginRequest,
    db: AsyncSession = Depends(get_db),
):
    """
    Login user.
    
    Args:
        request: Login request
        db: Database session
        
    Returns:
        Access and refresh tokens
    """
    # Check rate limit
    is_allowed, rate_limit_info = check_rate_limit(
        f"login:{request.email}",
        **RATE_LIMITS["auth"]
    )
    if not is_allowed:
        raise HTTPException(
            status_code=status.HTTP_429_TOO_MANY_REQUESTS,
            detail="Too many login attempts",
            headers={"Retry-After": str(rate_limit_info["reset"])},
        )
    
    user, access_token, refresh_token = await AuthService.authenticate_user(
        db=db,
        email=request.email,
        password=request.password,
    )
    
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid email or password",
        )
    
    return TokenResponse(
        access_token=access_token,
        refresh_token=refresh_token,
    )


@router.get("/me", response_model=UserResponse)
async def get_current_user_info(
    user: User = Depends(get_current_user),
):
    """
    Get current user information.
    
    Args:
        user: Current user
        
    Returns:
        User information
    """
    return user


@router.post("/logout")
async def logout(
    user: User = Depends(get_current_user),
):
    """
    Logout user (client-side token deletion).
    
    Args:
        user: Current user
        
    Returns:
        Success message
    """
    logger.info(f"User logged out: {user.email}")
    return {"message": "Logged out successfully"}

