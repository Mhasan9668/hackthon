"""Environment configuration with validation for the RAG system."""

import os
from typing import Optional
from pydantic import BaseModel, validator
from dotenv import load_dotenv
import logging

# Load environment variables
load_dotenv()

logger = logging.getLogger(__name__)

class EnvironmentConfig(BaseModel):
    """Configuration model with validation for all required environment variables."""

    # OpenAI Configuration
    OPENAI_API_KEY: str

    # Qdrant Configuration
    QDRANT_URL: str
    QDRANT_API_KEY: Optional[str] = None
    QDRANT_COLLECTION_NAME: str = "book_content"

    # Database Configuration
    DATABASE_URL: str

    # Optional Server Configuration
    SERVER_HOST: str = "0.0.0.0"
    SERVER_PORT: int = 8000
    LOG_LEVEL: str = "INFO"

    # CORS Configuration
    ALLOWED_ORIGINS: str = "*"  # Comma-separated list of allowed origins
    ALLOWED_HOSTS: str = "*"  # Comma-separated list of allowed hosts

    # Rate Limiting (if implemented)
    RATE_LIMIT_REQUESTS: int = 100
    RATE_LIMIT_WINDOW: int = 3600  # seconds

    @validator('OPENAI_API_KEY')
    def validate_openai_api_key(cls, v):
        """Validate OpenAI API key format."""
        if not v:
            raise ValueError('OPENAI_API_KEY is required')
        if not v.startswith('sk-'):
            logger.warning("OpenAI API key should typically start with 'sk-', but this format wasn't found.")
        return v

    @validator('QDRANT_URL')
    def validate_qdrant_url(cls, v):
        """Validate Qdrant URL format."""
        if not v:
            raise ValueError('QDRANT_URL is required')
        if not (v.startswith('http://') or v.startswith('https://')):
            raise ValueError('QDRANT_URL must start with http:// or https://')
        return v

    @validator('DATABASE_URL')
    def validate_database_url(cls, v):
        """Validate Database URL format."""
        if not v:
            raise ValueError('DATABASE_URL is required')
        if not v.startswith(('postgresql+', 'postgres+')):
            logger.warning("DATABASE_URL doesn't seem to be a PostgreSQL URL, but this might be intentional.")
        return v

    @validator('SERVER_PORT')
    def validate_server_port(cls, v):
        """Validate server port range."""
        if not (1 <= v <= 65535):
            raise ValueError('SERVER_PORT must be between 1 and 65535')
        return v

    class Config:
        """Pydantic config to allow extra fields and other settings."""
        env_file = ".env"
        env_file_encoding = "utf-8"
        case_sensitive = True

def get_environment_config() -> EnvironmentConfig:
    """
    Get environment configuration with validation.

    This function loads all environment variables and validates them.
    If any required variables are missing or invalid, it raises an exception.
    """
    try:
        config = EnvironmentConfig()
        logger.info("Environment configuration loaded and validated successfully")
        return config
    except Exception as e:
        logger.error(f"Failed to load environment configuration: {str(e)}")
        raise

# Global configuration instance
config = get_environment_config()

def get_env_var(var_name: str, default: Optional[str] = None) -> Optional[str]:
    """
    Get environment variable with logging.

    Args:
        var_name: Name of the environment variable
        default: Default value if not found

    Returns:
        Value of the environment variable or default
    """
    value = os.getenv(var_name, default)
    if value is None:
        logger.warning(f"Environment variable {var_name} not set, using default or None")
    else:
        # Log a masked version of sensitive values
        if any(keyword in var_name.upper() for keyword in ['KEY', 'SECRET', 'TOKEN', 'PASSWORD']):
            logger.debug(f"Environment variable {var_name} set (value masked)")
        else:
            logger.debug(f"Environment variable {var_name} set to: {value}")
    return value

def validate_required_vars():
    """
    Additional runtime validation for required environment variables.
    """
    required_vars = [
        "OPENAI_API_KEY",
        "QDRANT_URL",
        "DATABASE_URL"
    ]

    missing_vars = []
    for var in required_vars:
        if not os.getenv(var):
            missing_vars.append(var)

    if missing_vars:
        error_msg = f"Missing required environment variables: {', '.join(missing_vars)}"
        logger.error(error_msg)
        raise ValueError(error_msg)

# Run initial validation when module is imported
validate_required_vars()