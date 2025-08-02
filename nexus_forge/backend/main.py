"""
FastAPI application for Nexus Forge backend with hybrid database architecture.
"""
import logging
from contextlib import asynccontextmanager
from typing import Dict, Any
from datetime import datetime

from fastapi import FastAPI, HTTPException, Depends, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
import uvicorn

from nexus_forge.config import settings
from nexus_forge.database.connection import db_manager
from nexus_forge.database.schemas import HealthCheck
from nexus_forge.backend.routes import auth
from nexus_forge.knowledge_graph import kg_manager

# Configure logging
logging.basicConfig(
    filename="logs/app.log",        # Log to this file
    filemode="a",              # Append mode (use "w" to overwrite)
    encoding="utf-8",
    level=logging.INFO, 
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s", datefmt="%Y-%m-%d %H:%M:%S"
)
logger = logging.getLogger(__name__)

# Silence the "1 change detected" INFO logs from watchfiles
logging.getLogger("watchfiles.main").setLevel(logging.WARNING)

# Security
security = HTTPBearer()


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifespan management for hybrid database system."""
    # Startup
    logger.info("Starting Nexus Forge backend with hybrid database architecture...")
    
    try:
        # Initialize PostgreSQL tables
        await db_manager.create_tables()
        logger.info("PostgreSQL tables initialized")
        
        # Check PostgreSQL connection
        if await db_manager.health_check():
            logger.info("PostgreSQL connection established")
        else:
            logger.warning("PostgreSQL connection failed")
            
        # Initialize Neo4j knowledge graph schema
        kg_manager.initialize_schema()
        logger.info("Neo4j knowledge graph initialized")
        
    except Exception as e:
        logger.error(f"Failed to initialize hybrid database system: {e}")
        raise
    
    yield
    
    # Shutdown
    logger.info("Shutting down Nexus Forge backend...")
    await db_manager.close()
    kg_manager.close()
    logger.info("Database connections closed")


# Create FastAPI application
app = FastAPI(
    title=settings.PROJECT_NAME,
    description="""
    **Nexus Forge: AI-Powered Collaborative World-Building Environment**
    
    A sophisticated platform with hybrid database architecture:
    
    ## Database Architecture
    - 🏗️ **PostgreSQL**: User management, authentication, world metadata
    - 🕸️ **Neo4j**: Knowledge graph for world-building entities and relationships
    - 🤖 **AI Agents**: Multi-agent system for intelligent content generation
    
    ## Key Features
    - **Secure Authentication**: JWT-based user authentication and session management
    - **Knowledge Graph**: Rich, interconnected world data with complex relationships
    - **Multi-Agent AI**: Specialized agents for different world-building tasks
    - **Real-time Collaboration**: Collaborative world-building with permission management
    - **Scalable Architecture**: Optimized data storage for different use cases
    
    This service handles user requests, authentication, and orchestrates tasks
    by communicating with both the PostgreSQL database for user data and
    the Neo4j knowledge graph for world-building content.
    """,
    version="1.0.0",
    openapi_url=f"{settings.API_V1_STR}/openapi.json",
    lifespan=lifespan
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=[str(origin) for origin in settings.BACKEND_CORS_ORIGINS],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(auth.router, prefix=f"{settings.API_V1_STR}", tags=["Authentication"])
# Future routers for world-building functionality:
# app.include_router(worlds.router, prefix=f"{settings.API_V1_STR}/worlds", tags=["Worlds"])
# app.include_router(knowledge_graph.router, prefix=f"{settings.API_V1_STR}/kg", tags=["Knowledge Graph"])
# app.include_router(agents.router, prefix=f"{settings.API_V1_STR}/agents", tags=["AI Agents"])


@app.get("/")
async def root():
    """Root endpoint with system information."""
    return {
        "message": "Welcome to Nexus Forge - AI-Powered World Building",
        "description": "Collaborative world-building environment with hybrid database architecture",
        "version": "1.0.0",
        "architecture": {
            "postgresql": "User management and authentication",
            "neo4j": "Knowledge graph for world-building",
            "ai_agents": "Multi-agent content generation"
        },
        "docs": "/docs",
        "api_prefix": settings.API_V1_STR
    }


@app.get("/health", response_model=HealthCheck)
async def health_check() -> HealthCheck:
    """Health check endpoint for hybrid database system."""
    try:
        # Test PostgreSQL connection
        postgres_healthy = await db_manager.health_check()
        
        # Test Neo4j connection
        try:
            kg_manager.execute_query("RETURN 1")
            neo4j_healthy = True
        except Exception as e:
            logger.warning(f"Neo4j health check failed: {e}")
            neo4j_healthy = False
        
        overall_status = "healthy" if postgres_healthy and neo4j_healthy else "degraded"
        
        return HealthCheck(
            status=overall_status,
            database=postgres_healthy,
            neo4j=neo4j_healthy,
            timestamp=datetime.utcnow()
        )
        
    except Exception as e:
        logger.error(f"Health check failed: {e}")
        return HealthCheck(
            status="unhealthy",
            database=False,
            neo4j=False,
            timestamp=datetime.utcnow()
        )


if __name__ == "__main__":
    uvicorn.run(
        "nexus_forge.backend.main:app",
        host="0.0.0.0",
        port=8000,
        reload=True if settings.ENVIRONMENT == "development" else False
    )
