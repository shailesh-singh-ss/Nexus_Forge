"""
Authentication routes for user registration, login, and token management.
"""
from typing import Optional
from fastapi import APIRouter, Depends, HTTPException, status, Request
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from sqlalchemy.ext.asyncio import AsyncSession

from nexus_forge.database import get_db_session, UserCreate, UserLogin, UserPublic, Token, APIResponse
from nexus_forge.backend.services.auth import AuthService, PermissionService
from nexus_forge.database.models import User

router = APIRouter(prefix="/auth", tags=["Authentication"])
security = HTTPBearer()


async def get_auth_service(db: AsyncSession = Depends(get_db_session)) -> AuthService:
    """Dependency to get authentication service."""
    return AuthService(db)


async def get_permission_service(db: AsyncSession = Depends(get_db_session)) -> PermissionService:
    """Dependency to get permission service."""
    return PermissionService(db)


async def get_current_user(
    credentials: HTTPAuthorizationCredentials = Depends(security),
    auth_service: AuthService = Depends(get_auth_service)
) -> User:
    """Dependency to get current authenticated user."""
    return await auth_service.get_current_user(credentials.credentials)


async def get_current_active_user(current_user: User = Depends(get_current_user)) -> User:
    """Dependency to get current active user."""
    if not current_user.is_active:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Inactive user"
        )
    return current_user


@router.post("/register", response_model=APIResponse)
async def register(
    user_data: UserCreate,
    request: Request,
    auth_service: AuthService = Depends(get_auth_service)
):
    """Register a new user account."""
    try:
        user = await auth_service.register_user(user_data)
        
        # Create initial session
        device_info = {
            "user_agent": request.headers.get("user-agent"),
            "ip_address": getattr(request.client, 'host', None) if request.client else None
        }
        token = await auth_service.create_user_session(user, device_info)
        
        return APIResponse(
            success=True,
            message="User registered successfully",
            data={
                "user": UserPublic.model_validate(user),
                "token": token
            }
        )
        
    except HTTPException as e:
        raise e
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to register user"
        )


@router.post("/login", response_model=APIResponse)
async def login(
    login_data: UserLogin,
    request: Request,
    auth_service: AuthService = Depends(get_auth_service)
):
    """Authenticate user and return access token."""
    try:
        user = await auth_service.authenticate_user(login_data)
        
        # Create session
        device_info = {
            "user_agent": request.headers.get("user-agent"),
            "ip_address": getattr(request.client, 'host', None) if request.client else None
        }
        token = await auth_service.create_user_session(user, device_info)
        
        return APIResponse(
            success=True,
            message="Login successful",
            data={
                "user": UserPublic.model_validate(user),
                "token": token
            }
        )
        
    except HTTPException as e:
        raise e
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Login failed"
        )


@router.post("/refresh", response_model=Token)
async def refresh_token(
    refresh_token: str,
    auth_service: AuthService = Depends(get_auth_service)
):
    """Refresh access token using refresh token."""
    try:
        return await auth_service.refresh_token(refresh_token)
    except HTTPException as e:
        raise e
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to refresh token"
        )


@router.post("/logout", response_model=APIResponse)
async def logout(
    refresh_token: str,
    auth_service: AuthService = Depends(get_auth_service)
):
    """Logout user by invalidating session."""
    try:
        success = await auth_service.logout(refresh_token)
        
        if success:
            return APIResponse(
                success=True,
                message="Logged out successfully"
            )
        else:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Invalid refresh token"
            )
            
    except HTTPException as e:
        raise e
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Logout failed"
        )


@router.get("/me", response_model=UserPublic)
async def get_current_user_info(current_user: User = Depends(get_current_active_user)):
    """Get current user information."""
    return UserPublic.model_validate(current_user)


@router.post("/verify-token", response_model=APIResponse)
async def verify_token(
    current_user: User = Depends(get_current_active_user)
):
    """Verify if current token is valid."""
    return APIResponse(
        success=True,
        message="Token is valid",
        data={"user": UserPublic.model_validate(current_user)}
    )
