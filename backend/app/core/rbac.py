"""Role-Based Access Control (RBAC) utilities."""

from typing import List, Optional
import os
from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from starlette.authentication import AuthCredentials
from sqlalchemy.ext.asyncio import AsyncSession
from app.models import User, RoleEnum
from app.core.database import get_db
from app.services.auth_service import AuthService
import logging

logger = logging.getLogger(__name__)

security = HTTPBearer(auto_error=False)

# Guest mode configuration
ALLOW_GUEST_MODE = os.getenv("ALLOW_GUEST_MODE", "false").lower() == "true"
GUEST_USER_EMAIL = os.getenv("GUEST_USER_EMAIL", "guest@demo.local")
GUEST_USER_ID = os.getenv("GUEST_USER_ID", "guest-demo-user")


async def get_current_user(
    credentials = Depends(security),
    db: AsyncSession = Depends(get_db),
) -> User:
    """
    Get current authenticated user.
    
    Args:
        credentials: HTTP bearer credentials
        db: Database session
        
    Returns:
        Current user
        
    Raises:
        HTTPException: If token is invalid or user not found
    """
    token = credentials.credentials
    user_id = AuthService.validate_access_token(token)
    
    if not user_id:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or expired token",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    user = await AuthService.get_user_by_id(db, user_id)
    if not user or not user.is_active:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="User not found or inactive",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    return user


async def require_role(
    required_roles: List[RoleEnum],
) -> callable:
    """
    Create a dependency that requires specific roles.
    
    Args:
        required_roles: List of required roles
        
    Returns:
        Dependency function
    """
    async def check_role(user: User = Depends(get_current_user)) -> User:
        if user.role not in required_roles:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail=f"User role {user.role} not authorized for this action",
            )
        return user
    
    return check_role


# Convenience functions for common role checks
async def require_admin(user: User = Depends(get_current_user)) -> User:
    """Require admin role."""
    if user.role != RoleEnum.ADMIN:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Admin role required",
        )
    return user


async def require_corporate_manager(user: User = Depends(get_current_user)) -> User:
    """Require corporate manager role."""
    if user.role not in [RoleEnum.CORPORATE_MANAGER, RoleEnum.ADMIN]:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Corporate manager role required",
        )
    return user


async def require_analyst(user: User = Depends(get_current_user)) -> User:
    """Require analyst role."""
    if user.role not in [RoleEnum.ANALYST, RoleEnum.ADMIN]:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Analyst role required",
        )
    return user


async def get_current_user_optional(
    credentials: Optional[HTTPAuthorizationCredentials] = Depends(security),
    db: AsyncSession = Depends(get_db),
) -> Optional[User]:
    """
    Get current user if authenticated, otherwise None.

    Args:
        credentials: HTTP bearer credentials
        db: Database session

    Returns:
        Current user or None
    """
    if not credentials:
        return None

    token = credentials.credentials
    user_id = AuthService.validate_access_token(token)

    if not user_id:
        return None

    user = await AuthService.get_user_by_id(db, user_id)
    if not user or not user.is_active:
        return None

    return user


async def get_current_user_or_guest(
    credentials: Optional[HTTPAuthorizationCredentials] = Depends(security),
    db: AsyncSession = Depends(get_db),
) -> User:
    """
    Get current authenticated user, or return guest user if guest mode is enabled.

    Args:
        credentials: HTTP bearer credentials
        db: Database session

    Returns:
        Current user or guest user

    Raises:
        HTTPException: If authentication fails and guest mode is disabled
    """
    # Try to get authenticated user
    if credentials:
        token = credentials.credentials

        # Check if this is a guest mode token FIRST (before JWT validation)
        if token == "guest-mode-token":
            if ALLOW_GUEST_MODE:
                # Return guest user for guest mode token
                guest_user = User(
                    id=GUEST_USER_ID,
                    email=GUEST_USER_EMAIL,
                    username="guest",
                    password_hash="",
                    role=RoleEnum.INDIVIDUAL,
                    is_active=True,
                    is_verified=False,
                    is_email_verified=False,
                )
                logger.info("Guest mode access granted with guest-mode-token")
                return guest_user
            else:
                # Guest mode disabled but guest token provided
                raise HTTPException(
                    status_code=status.HTTP_401_UNAUTHORIZED,
                    detail="Guest mode is not enabled",
                    headers={"WWW-Authenticate": "Bearer"},
                )

        # Try to validate as JWT token
        user_id = AuthService.validate_access_token(token)

        if user_id:
            user = await AuthService.get_user_by_id(db, user_id)
            if user and user.is_active:
                return user

    # If guest mode is enabled and no credentials, return guest user
    if ALLOW_GUEST_MODE:
        # Create a temporary guest user object (not persisted)
        guest_user = User(
            id=GUEST_USER_ID,
            email=GUEST_USER_EMAIL,
            username="guest",
            password_hash="",
            role=RoleEnum.INDIVIDUAL,
            is_active=True,
            is_verified=False,
            is_email_verified=False,
        )
        logger.info("Guest mode access granted (no credentials)")
        return guest_user

    # If no credentials and guest mode disabled, raise error
    raise HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Authentication required",
        headers={"WWW-Authenticate": "Bearer"},
    )

