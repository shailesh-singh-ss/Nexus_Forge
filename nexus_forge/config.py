"""
Configuration management for Nexus Forge.
"""
from typing import List
from pydantic_settings import BaseSettings, SettingsConfigDict
from pydantic import AnyHttpUrl, SecretStr


class Settings(BaseSettings):
    """Application settings."""

    def __init__(self, **values):
        super().__init__(**values)

    model_config = SettingsConfigDict(
        env_file=".env",
        case_sensitive=True,
        env_file_encoding="utf-8",
        extra="ignore",
        validate_assignment=False,
    )

    # API Configuration
    API_V1_STR: str = "/api/v1"
    PROJECT_NAME: str = "Nexus Forge"
    
    # Security
    SECRET_KEY: str
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30

    # PostgreSQL Database (for users, auth, world metadata)
    POSTGRES_HOST: str = "localhost"
    POSTGRES_PORT: int = 5432
    POSTGRES_DB: str = "nexus_forge"
    POSTGRES_USER: str = "postgres"
    POSTGRES_PASSWORD: str
    DATABASE_ECHO: bool = False  # Enable SQLAlchemy logging
    SESSION_EXPIRE_DAYS: int = 30  # Session expiration in days
    
    @property
    def DATABASE_URL(self) -> str:
        """PostgreSQL database URL for SQLAlchemy."""
        return f"postgresql://{self.POSTGRES_USER}:{self.POSTGRES_PASSWORD}@{self.POSTGRES_HOST}:{self.POSTGRES_PORT}/{self.POSTGRES_DB}"

    # Neo4j Database (for knowledge graph only)
    NEO4J_URI: str
    NEO4J_USERNAME: str
    NEO4J_PASSWORD: str
    # LLM APIs
    OPENAI_API_KEY: SecretStr 
    ANTHROPIC_API_KEY: SecretStr 
    GOOGLE_API_KEY: SecretStr
    GROQ_API_KEY: SecretStr
    GEMINI_API_KEY: str

    # Image Generation
    FIREWORKS_API_KEY: str
    # Web Search
    SERPAPI_KEY: str
    # CORS
    BACKEND_CORS_ORIGINS: List[AnyHttpUrl] = []
    
    # Environment
    ENVIRONMENT: str = "development"
    


# Global settings instance
settings = Settings()
