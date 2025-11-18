"""
Configuration settings using Pydantic
"""

import os
from pathlib import Path
from pydantic_settings import BaseSettings
from pydantic import Field


class Settings(BaseSettings):
    """Application settings"""
    
    # OpenAI Configuration
    OPENAI_API_KEY: str = Field(default="", env="OPENAI_API_KEY")
    OPENAI_MODEL: str = Field(default="gpt-4o", env="OPENAI_MODEL")
    OPENAI_EMBEDDING_MODEL: str = Field(
        default="text-embedding-3-small", 
        env="OPENAI_EMBEDDING_MODEL"
    )
    
    # Database Configuration
    DATABASE_PATH: str = Field(
        default="data/database/products.db",
        env="DATABASE_PATH"
    )
    VECTOR_DB_PATH: str = Field(
        default="data/database/vector_db",
        env="VECTOR_DB_PATH"
    )
    
    # Scraping Configuration
    SCRAPING_BASE_URL: str = Field(
        default="https://shop.kingarthurbaking.com/mixes",
        env="SCRAPING_BASE_URL"
    )
    SCRAPING_DELAY: float = Field(default=1.0, env="SCRAPING_DELAY")
    SCRAPING_TIMEOUT: int = Field(default=100, env="SCRAPING_TIMEOUT")
    
    # Data Paths
    DATA_RAW_PATH: Path = Field(
        default=Path("data/raw"),
        env="DATA_RAW_PATH"
    )
    DATA_PROCESSED_PATH: Path = Field(
        default=Path("data/processed"),
        env="DATA_PROCESSED_PATH"
    )
    
    # Application Configuration
    DEBUG: bool = Field(default=False, env="DEBUG")
    LOG_LEVEL: str = Field(default="INFO", env="LOG_LEVEL")
    
    # Hugging Face Spaces Configuration
    HF_SPACE_NAME: str = Field(
        default="king-arthur-baking-chatbot",
        env="HF_SPACE_NAME"
    )
    
    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"
        case_sensitive = True


# Create settings instance (will fail if required fields are missing)
# For initial setup, we'll create it lazily or with defaults
try:
    settings = Settings()
except Exception as e:
    # If settings fail to load, create with defaults
    # This allows the project to be set up before .env is configured
    import os
    os.environ.setdefault("OPENAI_API_KEY", "")
    settings = Settings()

# Ensure data directories exist
settings.DATA_RAW_PATH.mkdir(parents=True, exist_ok=True)
settings.DATA_PROCESSED_PATH.mkdir(parents=True, exist_ok=True)
Path(settings.DATABASE_PATH).parent.mkdir(parents=True, exist_ok=True)
Path(settings.VECTOR_DB_PATH).parent.mkdir(parents=True, exist_ok=True)

