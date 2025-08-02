"""
Database initialization script.
Creates tables and sets up initial data for the hybrid database architecture.
"""
import asyncio
from sqlalchemy.ext.asyncio import create_async_engine
from nexus_forge.config import settings
from nexus_forge.database.models import Base
from nexus_forge.database.connection import db_manager


async def create_tables():
    """Create all PostgreSQL tables."""
    print("Creating PostgreSQL tables...")
    
    try:
        await db_manager.create_tables()
        print("✅ PostgreSQL tables created successfully")
    except Exception as e:
        print(f"❌ Error creating PostgreSQL tables: {e}")
        raise


async def check_database_connection():
    """Check if database connections are working."""
    print("Checking database connections...")
    
    try:
        # Check PostgreSQL connection
        pg_healthy = await db_manager.health_check()
        if pg_healthy:
            print("✅ PostgreSQL connection successful")
        else:
            print("❌ PostgreSQL connection failed")
            return False
        
        return True
        
    except Exception as e:
        print(f"❌ Database connection error: {e}")
        return False


async def init_database():
    """Initialize the hybrid database system."""
    print("🚀 Initializing Nexus Forge Database System")
    print("=" * 50)
    
    # Check connections first
    if not await check_database_connection():
        print("❌ Database initialization failed - connection issues")
        return False
    
    # Create PostgreSQL tables
    await create_tables()
    
    print("=" * 50)
    print("✅ Database initialization completed successfully!")
    print("\nDatabase Configuration:")
    print(f"  PostgreSQL: {settings.POSTGRES_HOST}:{settings.POSTGRES_PORT}/{settings.POSTGRES_DB}")
    print(f"  Neo4j: {settings.NEO4J_URI}")
    print("\nNext steps:")
    print("  1. Start the FastAPI server: uvicorn nexus_forge.main:app --reload")
    print("  2. Visit http://localhost:8000/docs to see the API documentation")
    print("  3. Register a new user account to begin world-building")
    
    return True


if __name__ == "__main__":
    asyncio.run(init_database())
