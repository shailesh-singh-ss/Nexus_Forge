"""
Database package for Nexus Forge.
Provides SQLAlchemy models, schemas, and repositories for PostgreSQL operations.
"""
from nexus_forge.database.connection import db_manager, get_db_session, get_db
from nexus_forge.database.models import (
    User, World, WorldCollaborator, UserSession, 
    WorldBuildingSession, GeneratedContent, SystemAuditLog
)
from nexus_forge.database.schemas import (
    UserCreate, UserUpdate, UserInDB, UserPublic, UserLogin,
    WorldCreate, WorldUpdate, WorldInDB, WorldPublic, WorldWithCollaborators,
    WorldCollaboratorCreate, WorldCollaboratorUpdate, WorldCollaboratorInDB,
    WorldCollaboratorPublic, WorldCollaboratorInvite,
    Token, TokenData, HealthCheck, APIResponse, ErrorResponse
)
from nexus_forge.database.repositories import (
    UserRepository, WorldRepository, WorldCollaboratorRepository,
    UserSessionRepository, GeneratedContentRepository
)

__all__ = [
    # Connection
    "db_manager",
    "get_db_session",
    "get_db",
    
    # Models
    "User",
    "World", 
    "WorldCollaborator",
    "UserSession",
    "WorldBuildingSession",
    "GeneratedContent",
    "SystemAuditLog",
    
    # Schemas
    "UserCreate",
    "UserUpdate", 
    "UserInDB",
    "UserPublic",
    "UserLogin",
    "WorldCreate",
    "WorldUpdate",
    "WorldInDB", 
    "WorldPublic",
    "WorldWithCollaborators",
    "WorldCollaboratorCreate",
    "WorldCollaboratorUpdate",
    "WorldCollaboratorInDB",
    "WorldCollaboratorPublic",
    "WorldCollaboratorInvite",
    "Token",
    "TokenData",
    "HealthCheck",
    "APIResponse",
    "ErrorResponse",
    
    # Repositories
    "UserRepository",
    "WorldRepository",
    "WorldCollaboratorRepository", 
    "UserSessionRepository",
    "GeneratedContentRepository",
]
