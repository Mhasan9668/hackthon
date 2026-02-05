"""Pytest configuration for backend tests."""

import sys
import os
from pathlib import Path

# Add the backend/src directory to the Python path so imports work
sys.path.insert(0, str(Path(__file__).parent.parent / "src"))

# Import environment configuration to ensure it's available
try:
    from backend.src.config.env import config
except ImportError:
    # If config is not available, we'll mock it for testing
    import pytest
    from unittest.mock import Mock

    # Create a mock config that provides the expected attributes
    class MockConfig:
        OPENAI_API_KEY = "test-key"
        QDRANT_URL = "http://localhost:6333"
        QDRANT_API_KEY = None
        QDRANT_COLLECTION_NAME = "test_collection"
        DATABASE_URL = "sqlite+aiosqlite:///./test.db"
        SERVER_HOST = "localhost"
        SERVER_PORT = 8000
        LOG_LEVEL = "INFO"
        ALLOWED_ORIGINS = "*"
        ALLOWED_HOSTS = "*"
        RATE_LIMIT_REQUESTS = 100
        RATE_LIMIT_WINDOW = 3600

    config = MockConfig()


def pytest_configure(config):
    """Configure pytest."""
    config.addinivalue_line("markers", "unit: marks tests as unit tests")
    config.addinivalue_line("markers", "integration: marks tests as integration tests")


def pytest_runtest_setup(item):
    """Setup for each test."""
    # Check if the test is async and mark it appropriately
    if hasattr(item.function, "__name__") and item.function.__name__.startswith("test_"):
        if asyncio.iscoroutinefunction(item.function):
            # Import here to avoid issues if asyncio is not available
            import asyncio
            # Ensure we're using an event loop for async tests
            if not hasattr(asyncio, '_nest_patched'):
                try:
                    import pytest_asyncio
                except ImportError:
                    pass