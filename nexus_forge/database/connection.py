"""
Database connection and session management for PostgreSQL.
Handles SQLAlchemy setup, connection pooling, and session lifecycle.
"""
from contextlib import asynccontextmanager, contextmanager
from typing import AsyncGenerator, Generator

from sqlalchemy import create_engine
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession, async_sessionmaker
from sqlalchemy.orm import sessionmaker, Session
from sqlalchemy import text

from nexus_forge.config import settings
from nexus_forge.database.models import Base


class DatabaseManager:
    """Manages PostgreSQL database connections and sessions."""
    
    def __init__(self):
        # Async engine for FastAPI async routes
        self.async_engine = create_async_engine(
            settings.DATABASE_URL.replace(
            "postgresql://", "postgresql+asyncpg://"
            ),
            echo=settings.DATABASE_ECHO,
            pool_size=10,
            max_overflow=20,
            pool_pre_ping=True,
            pool_recycle=300
        )
        
        # Sync engine for migrations and admin tasks
        self.sync_engine = create_engine(
            settings.DATABASE_URL.replace("postgresql://", "postgresql+psycopg2://"),
            echo=settings.DATABASE_ECHO,
            pool_size=5,
            max_overflow=10,
            pool_pre_ping=True,
            pool_recycle=300
        )
        
        # Session factories
        self.async_session_factory = async_sessionmaker(
            bind=self.async_engine,
            class_=AsyncSession,
            expire_on_commit=False
        )
        
        self.sync_session_factory = sessionmaker(
            bind=self.sync_engine,
            expire_on_commit=False
        )
    
    async def create_tables(self):
        """Create all database tables."""
        async with self.async_engine.begin() as conn:
            await conn.run_sync(Base.metadata.create_all)
    
    async def drop_tables(self):
        """Drop all database tables."""
        async with self.async_engine.begin() as conn:
            await conn.run_sync(Base.metadata.drop_all)
    
    def create_tables_sync(self):
        """Create all database tables (synchronous)."""
        Base.metadata.create_all(bind=self.sync_engine)
    
    def drop_tables_sync(self):
        """Drop all database tables (synchronous)."""
        Base.metadata.drop_all(bind=self.sync_engine)
    
    @asynccontextmanager
    async def get_async_session(self) -> AsyncGenerator[AsyncSession, None]:
        """Get async database session with automatic cleanup."""
        async with self.async_session_factory() as session:
            try:
                yield session
                await session.commit()
            except Exception:
                await session.rollback()
                raise
            finally:
                await session.close()
    
    @contextmanager
    def get_sync_session(self) -> Generator[Session, None, None]:
        """Get sync database session with automatic cleanup."""
        session = self.sync_session_factory()
        try:
            yield session
            session.commit()
        except Exception:
            session.rollback()
            raise
        finally:
            session.close()
            
    async def health_check(self) -> bool:
        """Check if database connection is healthy."""
        try:
            async with self.get_async_session() as session:
                await session.execute(text("SELECT 1"))
                return True

        except Exception as e:
            print(f"Database health check failed: {e}")
            return False
    
    async def close(self):
        """Close all database connections."""
        await self.async_engine.dispose()
        self.sync_engine.dispose()


# Global database manager instance
db_manager = DatabaseManager()


# Dependency for FastAPI to get database session
async def get_db_session() -> AsyncGenerator[AsyncSession, None]:
    """FastAPI dependency to get database session."""
    async with db_manager.get_async_session() as session:
        yield session


# Context manager for manual session management
@asynccontextmanager
async def get_db() -> AsyncGenerator[AsyncSession, None]:
    """Context manager for getting database session."""
    async with db_manager.get_async_session() as session:
        yield session


