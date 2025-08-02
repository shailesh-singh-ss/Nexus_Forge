"""
Authentication and authorization services.
Handles user authentication, JWT tokens, and permission checks.
"""
import secrets
from datetime import datetime, timedelta, timezone
from typing import Optional, Dict, Any
from uuid import UUID

import bcrypt
from jose import JWTError, jwt
from fastapi import HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from nexus_forge.config import settings
from nexus_forge.database.repositories import UserRepository, UserSessionRepository
from nexus_forge.database.schemas import UserCreate, UserLogin, Token, TokenData
from nexus_forge.database.models import User


class AuthService:
    """Service for authentication operations."""
    
    def __init__(self, db_session: AsyncSession):
        self.db_session = db_session
        self.user_repo = UserRepository(db_session)
        self.session_repo = UserSessionRepository(db_session)
    
    def hash_password(self, password: str) -> str:
        """Hash a password using bcrypt."""
        salt = bcrypt.gensalt()
        return bcrypt.hashpw(password.encode('utf-8'), salt).decode('utf-8')
    
    def verify_password(self, password: str, hashed_password: str) -> bool:
        """Verify a password against its hash."""
        return bcrypt.checkpw(password.encode('utf-8'), hashed_password.encode('utf-8'))
    
    def create_access_token(self, data: Dict[str, Any], expires_delta: Optional[timedelta] = None) -> str:
        """Create JWT access token."""
        to_encode = data.copy()
        
        if expires_delta:
            expire = datetime.now(timezone.utc) + expires_delta
        else:
            expire = datetime.now(timezone.utc) + timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)
        
        to_encode.update({"exp": expire})
        encoded_jwt = jwt.encode(to_encode, settings.SECRET_KEY, algorithm=settings.ALGORITHM)
        return encoded_jwt
    
    def verify_token(self, token: str) -> Optional[TokenData]:
        """Verify and decode JWT token."""
        try:
            payload = jwt.decode(token, settings.SECRET_KEY, algorithms=[settings.ALGORITHM])
            user_id = payload.get("sub")
            username = payload.get("username")
            
            if not isinstance(user_id, str):
                return None
            
            return TokenData(
                user_id=UUID(user_id),
                username=username if isinstance(username, str) else None
            )
        except (JWTError, ValueError):
            return None
    
    async def register_user(self, user_data: UserCreate) -> User:
        """Register a new user."""
        # Check if username already exists
        existing_user = await self.user_repo.get_by_username(user_data.username)
        if existing_user:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Username already registered"
            )
        
        # Check if email already exists
        existing_email = await self.user_repo.get_by_email(user_data.email)
        if existing_email:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Email already registered"
            )
        
        # Hash password and create user
        hashed_password = self.hash_password(user_data.password)
        user = await self.user_repo.create(user_data, hashed_password)
        
        return user
    
    async def authenticate_user(self, login_data: UserLogin) -> User:
        """Authenticate user with username/password."""
        user = await self.user_repo.get_by_username(login_data.username)
        
        if not user or not self.verify_password(login_data.password, user.hashed_password):
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Incorrect username or password"
            )
        
        if not user.is_active:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="User account is deactivated"
            )
        
        # Update last login
        await self.user_repo.update_last_login(user.id)
        
        return user
    
    async def create_user_session(self, user: User, device_info: Optional[Dict] = None) -> Token:
        """Create authentication session and return tokens."""
        # Generate session token
        session_token = secrets.token_urlsafe(32)
        
        # Create access token
        access_token = self.create_access_token(
            data={"sub": str(user.id), "username": user.username}
        )
        
        # Create session record
        expires_at = datetime.now(timezone.utc) + timedelta(days=settings.SESSION_EXPIRE_DAYS)
        await self.session_repo.create_session(
            user_id=user.id,
            session_token=session_token,
            expires_at=expires_at,
            device_info=device_info
        )
        
        return Token(
            access_token=access_token,
            token_type="bearer",
            expires_in=settings.ACCESS_TOKEN_EXPIRE_MINUTES * 60,
            refresh_token=session_token
        )
    
    async def get_current_user(self, token: str) -> User:
        """Get current user from JWT token."""
        credentials_exception = HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Could not validate credentials",
            headers={"WWW-Authenticate": "Bearer"},
        )
        
        token_data = self.verify_token(token)
        if token_data is None or token_data.user_id is None:
            raise credentials_exception
        
        user = await self.user_repo.get_by_id(token_data.user_id)
        if user is None:
            raise credentials_exception
        
        if not user.is_active:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="User account is deactivated"
            )
        
        return user
    
    async def refresh_token(self, refresh_token: str) -> Token:
        """Refresh access token using refresh token."""
        session = await self.session_repo.get_by_token(refresh_token)
        if not session:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid refresh token"
            )
        
        user = await self.user_repo.get_by_id(session.user_id)
        if not user or not user.is_active:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="User not found or deactivated"
            )
        
        # Update session activity
        await self.session_repo.update_activity(refresh_token)
        
        # Create new access token
        access_token = self.create_access_token(
            data={"sub": str(user.id), "username": user.username}
        )
        
        return Token(
            access_token=access_token,
            token_type="bearer",
            expires_in=settings.ACCESS_TOKEN_EXPIRE_MINUTES * 60,
            refresh_token=refresh_token
        )
    
    async def logout(self, refresh_token: str) -> bool:
        """Logout user by invalidating session."""
        return await self.session_repo.invalidate_session(refresh_token)
    
    async def cleanup_expired_sessions(self) -> int:
        """Clean up expired sessions."""
        return await self.session_repo.cleanup_expired_sessions()


class PermissionService:
    """Service for authorization and permission checks."""
    
    def __init__(self, db_session: AsyncSession):
        self.db_session = db_session
    
    async def can_access_world(self, user: User, world_id: UUID, required_permission: str = "view") -> bool:
        """Check if user can access a world."""
        from nexus_forge.database.repositories import WorldRepository, WorldCollaboratorRepository
        
        world_repo = WorldRepository(self.db_session)
        collaborator_repo = WorldCollaboratorRepository(self.db_session)
        
        # Get world
        world = await world_repo.get_by_id(world_id)
        if not world:
            return False
        
        # Owner has all permissions
        if world.owner_id == user.id:
            return True
        
        # Check if world is public for view access
        if required_permission == "view" and world.is_public:
            return True
        
        # Check collaborator permissions
        collaborator = await collaborator_repo.get_collaborator(world_id, user.id)
        if not collaborator or collaborator.status != "accepted":
            return False
        
        # Permission mapping
        role_permissions = {
            "owner": ["view", "edit", "manage", "delete"],
            "editor": ["view", "edit"],
            "viewer": ["view"]
        }
        
        allowed_permissions = role_permissions.get(collaborator.role, [])
        return required_permission in allowed_permissions
    
    async def can_manage_world(self, user: User, world_id: UUID) -> bool:
        """Check if user can manage a world (owner only)."""
        from nexus_forge.database.repositories import WorldRepository
        
        world_repo = WorldRepository(self.db_session)
        world = await world_repo.get_by_id(world_id)
        
        return world is not None and world.owner_id == user.id
    
    def is_admin(self, user: User) -> bool:
        """Check if user is an admin."""
        return user.is_superuser
