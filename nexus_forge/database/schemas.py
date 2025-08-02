"""
Pydantic schemas for API request/response models.
Separate from SQLAlchemy models to provide clear API contracts.
"""
from datetime import datetime
from typing import Optional, List, Any, Dict
from uuid import UUID

from pydantic import BaseModel, EmailStr, Field, ConfigDict


class UserBase(BaseModel):
    """Base user schema with common fields."""
    username: str = Field(..., min_length=3, max_length=50)
    email: EmailStr
    full_name: Optional[str] = Field(None, max_length=255)
    bio: Optional[str] = None
    avatar_url: Optional[str] = None


class UserCreate(UserBase):
    """Schema for user creation."""
    password: str = Field(..., min_length=8, max_length=100)


class UserUpdate(BaseModel):
    """Schema for user updates."""
    full_name: Optional[str] = Field(None, max_length=255)
    bio: Optional[str] = None
    avatar_url: Optional[str] = None


class UserInDB(UserBase):
    """Schema for user data from database."""
    model_config = ConfigDict(from_attributes=True)
    
    id: UUID
    is_active: bool
    is_verified: bool
    is_superuser: bool
    created_at: datetime
    updated_at: Optional[datetime]
    last_login: Optional[datetime]


class UserPublic(BaseModel):
    """Public user schema (limited fields)."""
    model_config = ConfigDict(from_attributes=True)
    
    id: UUID
    username: str
    full_name: Optional[str]
    bio: Optional[str]
    avatar_url: Optional[str]
    created_at: datetime


class UserLogin(BaseModel):
    """Schema for user login."""
    username: str
    password: str


class Token(BaseModel):
    """Schema for authentication tokens."""
    access_token: str
    token_type: str = "bearer"
    expires_in: int
    refresh_token: Optional[str] = None


class TokenData(BaseModel):
    """Schema for token data."""
    user_id: Optional[UUID] = None
    username: Optional[str] = None


# World schemas
class WorldBase(BaseModel):
    """Base world schema."""
    name: str = Field(..., min_length=1, max_length=255)
    description: Optional[str] = None
    genre: Optional[str] = Field(None, max_length=100)
    tags: Optional[List[str]] = None
    is_public: bool = False


class WorldCreate(WorldBase):
    """Schema for world creation."""
    pass


class WorldUpdate(BaseModel):
    """Schema for world updates."""
    name: Optional[str] = Field(None, min_length=1, max_length=255)
    description: Optional[str] = None
    genre: Optional[str] = Field(None, max_length=100)
    tags: Optional[List[str]] = None
    is_public: Optional[bool] = None
    is_archived: Optional[bool] = None


class WorldInDB(WorldBase):
    """Schema for world data from database."""
    model_config = ConfigDict(from_attributes=True)
    
    id: UUID
    owner_id: UUID
    neo4j_namespace: str
    is_archived: bool
    created_at: datetime
    updated_at: Optional[datetime]
    last_accessed: Optional[datetime]


class WorldPublic(WorldBase):
    """Public world schema."""
    model_config = ConfigDict(from_attributes=True)
    
    id: UUID
    owner: UserPublic
    created_at: datetime
    last_accessed: Optional[datetime]


class WorldWithCollaborators(WorldInDB):
    """World schema with collaborator information."""
    model_config = ConfigDict(from_attributes=True)
    
    owner: UserPublic
    collaborators: List['WorldCollaboratorPublic'] = []


# Collaboration schemas
class WorldCollaboratorBase(BaseModel):
    """Base collaborator schema."""
    role: str = Field(default="viewer", pattern="^(owner|editor|viewer)$")
    permissions: Optional[Dict[str, Any]] = None


class WorldCollaboratorCreate(WorldCollaboratorBase):
    """Schema for adding collaborators."""
    user_id: UUID


class WorldCollaboratorUpdate(BaseModel):
    """Schema for updating collaborator permissions."""
    role: Optional[str] = Field(None, pattern="^(owner|editor|viewer)$")
    permissions: Optional[Dict[str, Any]] = None


class WorldCollaboratorInDB(WorldCollaboratorBase):
    """Schema for collaborator data from database."""
    model_config = ConfigDict(from_attributes=True)
    
    id: UUID
    world_id: UUID
    user_id: UUID
    status: str
    invited_at: datetime
    responded_at: Optional[datetime]


class WorldCollaboratorPublic(WorldCollaboratorBase):
    """Public collaborator schema."""
    model_config = ConfigDict(from_attributes=True)
    
    id: UUID
    user: UserPublic
    status: str
    invited_at: datetime


class WorldCollaboratorInvite(BaseModel):
    """Schema for collaboration invites."""
    email: EmailStr
    role: str = Field(default="viewer", pattern="^(editor|viewer)$")
    message: Optional[str] = None


# Session schemas
class WorldBuildingSessionBase(BaseModel):
    """Base session schema."""
    session_name: Optional[str] = Field(None, max_length=200)


class WorldBuildingSessionCreate(WorldBuildingSessionBase):
    """Schema for creating sessions."""
    world_id: UUID


class WorldBuildingSessionInDB(WorldBuildingSessionBase):
    """Schema for session data from database."""
    model_config = ConfigDict(from_attributes=True)
    
    id: UUID
    user_id: UUID
    world_id: UUID
    entities_created: int
    entities_modified: int
    relationships_created: int
    images_generated: int
    queries_executed: int
    started_at: datetime
    last_activity: datetime
    ended_at: Optional[datetime]
    is_active: bool


class WorldBuildingSessionPublic(WorldBuildingSessionBase):
    """Public session schema."""
    model_config = ConfigDict(from_attributes=True)
    
    id: UUID
    entities_created: int
    entities_modified: int
    relationships_created: int
    images_generated: int
    queries_executed: int
    started_at: datetime
    last_activity: datetime
    ended_at: Optional[datetime]
    is_active: bool


# Generated content schemas
class GeneratedContentBase(BaseModel):
    """Base generated content schema."""
    content_type: str = Field(..., max_length=50)
    prompt_used: Optional[str] = None
    model_used: Optional[str] = Field(None, max_length=100)
    agent_used: Optional[str] = Field(None, max_length=100)


class GeneratedContentCreate(GeneratedContentBase):
    """Schema for creating generated content records."""
    world_id: UUID
    content_hash: str = Field(..., max_length=64)
    storage_url: Optional[str] = Field(None, max_length=500)
    neo4j_node_id: Optional[str] = Field(None, max_length=100)
    generation_time_ms: Optional[int] = None
    content_preview: Optional[str] = None


class GeneratedContentInDB(GeneratedContentBase):
    """Schema for generated content from database."""
    model_config = ConfigDict(from_attributes=True)
    
    id: UUID
    world_id: UUID
    user_id: UUID
    content_hash: str
    storage_url: Optional[str]
    neo4j_node_id: Optional[str]
    generation_time_ms: Optional[int]
    content_preview: Optional[str]
    created_at: datetime


class GeneratedContentPublic(GeneratedContentBase):
    """Public generated content schema."""
    model_config = ConfigDict(from_attributes=True)
    
    id: UUID
    content_type: str
    content_preview: Optional[str]
    created_at: datetime


# Error schemas
class ErrorResponse(BaseModel):
    """Standard error response schema."""
    error: str
    detail: Optional[str] = None
    code: Optional[str] = None


class ValidationError(BaseModel):
    """Validation error schema."""
    field: str
    message: str


class ValidationErrorResponse(ErrorResponse):
    """Validation error response schema."""
    errors: List[ValidationError]


# Health check schemas
class HealthCheck(BaseModel):
    """Health check response schema."""
    status: str
    database: bool
    neo4j: bool
    timestamp: datetime


# API response wrapper
class APIResponse(BaseModel):
    """Generic API response wrapper."""
    success: bool = True
    message: Optional[str] = None
    data: Optional[Any] = None
    errors: Optional[List[str]] = None


# Update forward references
WorldWithCollaborators.model_rebuild()
WorldCollaboratorPublic.model_rebuild()
