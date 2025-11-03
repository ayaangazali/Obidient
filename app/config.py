"""Configuration settings for the Unsiloed Multi-Agent Platform."""
import os
from pathlib import Path
from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    """Application settings."""
    
    # API Keys
    UNSILOED_API_KEY: str = ""
    
    # Models
    EMBEDDING_MODEL: str = "sentence-transformers/all-MiniLM-L6-v2"
    
    # Chunking
    CHUNK_SIZE: int = 512
    CHUNK_OVERLAP: int = 64
    
    # Vector DB
    VECTOR_DB_TYPE: str = "faiss"
    
    # Directories
    DATA_DIR: Path = Path("./data")
    INDEX_DIR: Path = Path("./index")
    RULES_DIR: Path = Path("./rules")
    
    # Database
    DB_PATH: Path = Path("./index/metadata.db")
    
    # RAG Settings
    TOP_K: int = 8
    MMR_DIVERSITY: float = 0.3
    
    class Config:
        env_file = ".env"
        case_sensitive = True


# Global settings instance
settings = Settings()

# Ensure directories exist
settings.DATA_DIR.mkdir(exist_ok=True)
settings.INDEX_DIR.mkdir(exist_ok=True)
settings.RULES_DIR.mkdir(exist_ok=True)
