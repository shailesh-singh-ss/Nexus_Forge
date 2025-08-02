"""
Repository layer for database operations.
Provides clean interface for CRUD operations on SQLAlchemy models.
"""
from typing import Optional, List, Dict, Any
from uuid import UUID
from datetime import datetime, timezone

from sqlalchemy import select, update, delete, and_, or_, func
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from nexus_forge.database.models import (
    User, World, WorldCollaborator, UserSession, 
    WorldBuildingSession, GeneratedContent, SystemAuditLog
)
from nexus_forge.database.schemas import (
    UserCreate, UserUpdate, WorldCreate, WorldUpdate,
    WorldCollaboratorCreate, WorldCollaboratorUpdate,
    WorldBuildingSessionCreate, GeneratedContentCreate
)


class BaseRepository:
    """Base repository with common database operations."""
    
    def __init__(self, session: AsyncSession):
        self.session = session


class UserRepository(BaseRepository):
    """Repository for user operations."""
    
    async def create(self, user_data: UserCreate, hashed_password: str) -> User:
        """Create a new user."""
        user = User(
            username=user_data.username,
            email=user_data.email,
            full_name=user_data.full_name,
            bio=user_data.bio,
            avatar_url=user_data.avatar_url,
            hashed_password=hashed_password
        )
        self.session.add(user)
        await self.session.flush()
        await self.session.refresh(user)
        return user
    
    async def get_by_id(self, user_id: UUID) -> Optional[User]:
        """Get user by ID."""
        result = await self.session.execute(
            select(User).where(User.id == user_id)
        )
        return result.scalar_one_or_none()
    
    async def get_by_username(self, username: str) -> Optional[User]:
        """Get user by username."""
        result = await self.session.execute(
            select(User).where(User.username == username)
        )
        return result.scalar_one_or_none()
    
    async def get_by_email(self, email: str) -> Optional[User]:
        """Get user by email."""
        result = await self.session.execute(
            select(User).where(User.email == email)
        )
        return result.scalar_one_or_none()
    
    async def update(self, user_id: UUID, user_data: UserUpdate) -> Optional[User]:
        """Update user information."""
        update_data = user_data.model_dump(exclude_unset=True)
        if not update_data:
            return await self.get_by_id(user_id)
        
        update_data['updated_at'] = datetime.now(timezone.utc)
        
        await self.session.execute(
            update(User)
            .where(User.id == user_id)
            .values(**update_data)
        )
        return await self.get_by_id(user_id)
    
    async def update_last_login(self, user_id: UUID) -> None:
        """Update user's last login timestamp."""
        await self.session.execute(
            update(User)
            .where(User.id == user_id)
            .values(last_login=datetime.now(timezone.utc))
        )
    
    async def deactivate(self, user_id: UUID) -> Optional[User]:
        """Deactivate a user account."""
        await self.session.execute(
            update(User)
            .where(User.id == user_id)
            .values(is_active=False, updated_at=datetime.now(timezone.utc))
        )
        return await self.get_by_id(user_id)
    
    async def search_users(self, query: str, limit: int = 20) -> List[User]:
        """Search users by username or full name."""
        search_term = f"%{query}%"
        result = await self.session.execute(
            select(User)
            .where(
                and_(
                    User.is_active == True,
                    or_(
                        User.username.ilike(search_term),
                        User.full_name.ilike(search_term)
                    )
                )
            )
            .limit(limit)
        )
        return list(result.scalars().all())


class WorldRepository(BaseRepository):
    """Repository for world operations."""
    
    async def create(self, world_data: WorldCreate, owner_id: UUID) -> World:
        """Create a new world."""
        # Generate unique Neo4j namespace
        neo4j_namespace = f"world_{UUID(int=uuid.uuid4().int)}"
        
        world = World(
            name=world_data.name,
            description=world_data.description,
            genre=world_data.genre,
            tags=world_data.tags,
            is_public=world_data.is_public,
            owner_id=owner_id,
            neo4j_namespace=neo4j_namespace
        )
        self.session.add(world)
        await self.session.flush()
        await self.session.refresh(world)
        return world
    
    async def get_by_id(self, world_id: UUID, include_collaborators: bool = False) -> Optional[World]:
        """Get world by ID."""
        query = select(World).where(World.id == world_id)
        
        if include_collaborators:
            query = query.options(
                selectinload(World.collaborators).selectinload(WorldCollaborator.user),
                selectinload(World.owner)
            )
        
        result = await self.session.execute(query)
        return result.scalar_one_or_none()
    
    async def get_user_worlds(self, user_id: UUID, include_archived: bool = False) -> List[World]:
        """Get all worlds owned by a user."""
        query = select(World).where(World.owner_id == user_id)
        
        if not include_archived:
            query = query.where(World.is_archived == False)
        
        query = query.order_by(World.updated_at.desc())
        
        result = await self.session.execute(query)
        return list(result.scalars())
    
    async def get_collaborative_worlds(self, user_id: UUID) -> List[World]:
        """Get worlds where user is a collaborator."""
        result = await self.session.execute(
            select(World)
            .join(WorldCollaborator)
            .where(
                and_(
                    WorldCollaborator.user_id == user_id,
                    WorldCollaborator.status == "accepted",
                    World.is_archived == False
                )
            )
            .order_by(World.last_accessed.desc())
        )
        return list(result.scalars().all())
    
    async def get_public_worlds(self, limit: int = 50, offset: int = 0) -> List[World]:
        """Get public worlds."""
        result = await self.session.execute(
            select(World)
            .where(
                and_(
                    World.is_public == True,
                    World.is_archived == False
                )
            )
            .order_by(World.created_at.desc())
            .limit(limit)
            .offset(offset)
        )
        return list(result.scalars().all())
    
    async def update(self, world_id: UUID, world_data: WorldUpdate) -> Optional[World]:
        """Update world information."""
        update_data = world_data.model_dump(exclude_unset=True)
        if not update_data:
            return await self.get_by_id(world_id)
        
        update_data['updated_at'] = datetime.utcnow()
        
        await self.session.execute(
            update(World)
            .where(World.id == world_id)
            .values(**update_data)
        )
        return await self.get_by_id(world_id)
    
    async def update_last_accessed(self, world_id: UUID) -> None:
        """Update world's last accessed timestamp."""
        await self.session.execute(
            update(World)
            .where(World.id == world_id)
            .values(last_accessed=datetime.utcnow())
        )
    
    async def delete(self, world_id: UUID) -> bool:
        """Delete a world."""
        result = await self.session.execute(
            delete(World).where(World.id == world_id)
        )
        return result.rowcount > 0
    
    async def search_worlds(self, query: str, user_id: Optional[UUID] = None, limit: int = 20) -> List[World]:
        """Search public worlds by name or description."""
        search_term = f"%{query}%"
        
        base_query = select(World).where(
            and_(
                World.is_public == True,
                World.is_archived == False,
                or_(
                    World.name.ilike(search_term),
                    World.description.ilike(search_term),
                    World.genre.ilike(search_term)
                )
            )
        )
        
        if user_id:
            # Include user's own private worlds in search
            base_query = base_query.where(
                or_(
                    World.is_public == True,
                    World.owner_id == user_id
                )
            )
        
        result = await self.session.execute(
            base_query.order_by(World.created_at.desc()).limit(limit)
        )
        return list(result.scalars().all())


class WorldCollaboratorRepository(BaseRepository):
    """Repository for world collaboration operations."""
    
    async def add_collaborator(self, world_id: UUID, collaborator_data: WorldCollaboratorCreate) -> WorldCollaborator:
        """Add a collaborator to a world."""
        collaborator = WorldCollaborator(
            world_id=world_id,
            user_id=collaborator_data.user_id,
            role=collaborator_data.role,
            permissions=collaborator_data.permissions
        )
        self.session.add(collaborator)
        await self.session.flush()
        await self.session.refresh(collaborator)
        return collaborator
    
    async def get_collaborator(self, world_id: UUID, user_id: UUID) -> Optional[WorldCollaborator]:
        """Get collaborator relationship."""
        result = await self.session.execute(
            select(WorldCollaborator)
            .where(
                and_(
                    WorldCollaborator.world_id == world_id,
                    WorldCollaborator.user_id == user_id
                )
            )
        )
        return result.scalar_one_or_none()
    
    async def get_world_collaborators(self, world_id: UUID) -> List[WorldCollaborator]:
        """Get all collaborators for a world."""
        result = await self.session.execute(
            select(WorldCollaborator)
            .options(selectinload(WorldCollaborator.user))
            .where(WorldCollaborator.world_id == world_id)
        )
        return list(result.scalars())
    
    async def update_collaborator(self, world_id: UUID, user_id: UUID, 
                                update_data: WorldCollaboratorUpdate) -> Optional[WorldCollaborator]:
        """Update collaborator permissions."""
        update_dict = update_data.model_dump(exclude_unset=True)
        if not update_dict:
            return await self.get_collaborator(world_id, user_id)
        
        await self.session.execute(
            update(WorldCollaborator)
            .where(
                and_(
                    WorldCollaborator.world_id == world_id,
                    WorldCollaborator.user_id == user_id
                )
            )
            .values(**update_dict)
        )
        return await self.get_collaborator(world_id, user_id)
    
    async def respond_to_invitation(self, world_id: UUID, user_id: UUID, status: str) -> Optional[WorldCollaborator]:
        """Accept or decline collaboration invitation."""
        await self.session.execute(
            update(WorldCollaborator)
            .where(
                and_(
                    WorldCollaborator.world_id == world_id,
                    WorldCollaborator.user_id == user_id
                )
            )
            .values(status=status, responded_at=datetime.now(timezone.utc))
        )
        return await self.get_collaborator(world_id, user_id)
    
    async def remove_collaborator(self, world_id: UUID, user_id: UUID) -> bool:
        """Remove a collaborator from a world."""
        result = await self.session.execute(
            delete(WorldCollaborator)
            .where(
                and_(
                    WorldCollaborator.world_id == world_id,
                    WorldCollaborator.user_id == user_id
                )
            )
        )
        return result.rowcount > 0


class UserSessionRepository(BaseRepository):
    """Repository for user session operations."""
    
    async def create_session(self, user_id: UUID, session_token: str, 
                           expires_at: datetime, device_info: Optional[Dict] = None) -> UserSession:
        """Create a new user session."""
        session = UserSession(
            user_id=user_id,
            session_token=session_token,
            expires_at=expires_at,
            device_info=device_info
        )
        self.session.add(session)
        await self.session.flush()
        await self.session.refresh(session)
        return session
    
    async def get_by_token(self, session_token: str) -> Optional[UserSession]:
        """Get session by token."""
        result = await self.session.execute(
            select(UserSession)
            .where(
                and_(
                    UserSession.session_token == session_token,
                    UserSession.is_active == True,
                    UserSession.expires_at > datetime.now(timezone.utc)
                )
            )
        )
        return result.scalar_one_or_none()
    
    async def update_activity(self, session_token: str) -> None:
        """Update session last activity."""
        await self.session.execute(
            update(UserSession)
            .where(UserSession.session_token == session_token)
            .values(last_activity=datetime.now(timezone.utc))
        )
    
    async def invalidate_session(self, session_token: str) -> bool:
        """Invalidate a session."""
        result = await self.session.execute(
            update(UserSession)
            .where(UserSession.session_token == session_token)
            .values(is_active=False)
        )
        return result.rowcount > 0
    
    async def cleanup_expired_sessions(self) -> int:
        """Remove expired sessions."""
        result = await self.session.execute(
            delete(UserSession)
            .where(UserSession.expires_at < datetime.now(timezone.utc))
        )
        return result.rowcount


class GeneratedContentRepository(BaseRepository):
    """Repository for generated content tracking."""
    
    async def create(self, content_data: GeneratedContentCreate, user_id: UUID) -> GeneratedContent:
        """Record generated content."""
        content = GeneratedContent(
            world_id=content_data.world_id,
            user_id=user_id,
            content_type=content_data.content_type,
            content_hash=content_data.content_hash,
            storage_url=content_data.storage_url,
            neo4j_node_id=content_data.neo4j_node_id,
            prompt_used=content_data.prompt_used,
            model_used=content_data.model_used,
            agent_used=content_data.agent_used,
            generation_time_ms=content_data.generation_time_ms,
            content_preview=content_data.content_preview
        )
        self.session.add(content)
        await self.session.flush()
        await self.session.refresh(content)
        return content
    
    async def get_world_content(self, world_id: UUID, limit: int = 50) -> List[GeneratedContent]:
        """Get generated content for a world."""
        result = await self.session.execute(
            select(GeneratedContent)
            .where(GeneratedContent.world_id == world_id)
            .order_by(GeneratedContent.created_at.desc())
            .limit(limit)
        )
        return list(result.scalars().all())
    
    async def get_by_hash(self, content_hash: str) -> Optional[GeneratedContent]:
        """Get content by hash (for deduplication)."""
        result = await self.session.execute(
            select(GeneratedContent)
            .where(GeneratedContent.content_hash == content_hash)
        )
        return result.scalar_one_or_none()


# Import required module
import uuid
