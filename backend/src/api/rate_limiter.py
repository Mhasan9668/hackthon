"""Rate limiting configuration for the RAG API."""

from slowapi import Limiter, _rate_limit_exceeded_handler
from slowapi.util import get_remote_address
from slowapi.errors import RateLimitExceeded
from fastapi import FastAPI
import logging

from backend.src.config.env import config

logger = logging.getLogger(__name__)

# Create limiter instance with default limits from config
limiter = Limiter(
    key_func=get_remote_address,
    default_limits=[f"{config.RATE_LIMIT_REQUESTS} per {config.RATE_LIMIT_WINDOW} seconds"]
)

def add_rate_limiting(app: FastAPI):
    """Add rate limiting to the FastAPI application."""
    # Register the rate limit exceeded handler
    app.state.limiter = limiter
    app.add_exception_handler(RateLimitExceeded, _rate_limit_exceeded_handler)

    logger.info(f"Rate limiting configured: {config.RATE_LIMIT_REQUESTS} requests per {config.RATE_LIMIT_WINDOW} seconds")

# Import this limiter in your API routes to use
# Example usage in route:
# @limiter.limit("10 per minute")
# @router.get("/some-endpoint")
# async def some_endpoint():
#     ...