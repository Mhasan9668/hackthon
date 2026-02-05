from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from fastapi.middleware.trustedhost import TrustedHostMiddleware
from starlette.exceptions import HTTPException as StarletteHTTPException
import logging
from backend.src.config.env import config

# Import API routers
from backend.src.api.v1.chat import router as chat_router
from backend.src.api.v1.query import router as query_router
from backend.src.api.rate_limiter import add_rate_limiting

# Configure logging
logging.basicConfig(level=getattr(logging, config.LOG_LEVEL.upper(), logging.INFO))
logger = logging.getLogger(__name__)

app = FastAPI(
    title="Docusaurus RAG API",
    description="API for Retrieval-Augmented Generation system integrated with Docusaurus book",
    version="1.0.0"
)

# Add rate limiting
add_rate_limiting(app)

# Add CORS middleware
# Parse allowed origins from config (comma-separated string or wildcard)
allowed_origins = config.ALLOWED_ORIGINS
if allowed_origins == "*":
    origins_list = ["*"]
else:
    origins_list = [origin.strip() for origin in allowed_origins.split(",")]

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins_list,  # In production, replace with specific origins
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Add trusted host middleware for security
if hasattr(config, 'ALLOWED_HOSTS') and config.ALLOWED_HOSTS != "*":
    allowed_hosts = [host.strip() for host in config.ALLOWED_HOSTS.split(",")]
    app.add_middleware(TrustedHostMiddleware, allowed_hosts=allowed_hosts)


@app.exception_handler(RequestValidationError)
async def validation_exception_handler(request, exc):
    """Handle validation errors with detailed logging"""
    logger.error(f"Validation error for request {request.url}: {exc}")
    return JSONResponse(
        status_code=422,
        content={"detail": exc.errors(), "body": exc.body}
    )


@app.exception_handler(StarletteHTTPException)
async def http_exception_handler(request, exc):
    """Handle HTTP exceptions with detailed logging"""
    logger.warning(f"HTTP exception {exc.status_code} for request {request.url}: {exc.detail}")
    return JSONResponse(
        status_code=exc.status_code,
        content={"detail": exc.detail}
    )


@app.exception_handler(Exception)
async def general_exception_handler(request, exc):
    """Handle general exceptions with detailed logging"""
    logger.error(f"Unhandled exception for request {request.url}: {str(exc)}", exc_info=True)
    return JSONResponse(
        status_code=500,
        content={"detail": "Internal server error"}
    )

# Include API routes
app.include_router(chat_router, prefix="/api/v1", tags=["chat"])
app.include_router(query_router, prefix="/api/v1", tags=["query"])

@app.get("/")
def read_root():
    return {"message": "Docusaurus RAG API is running!"}

@app.get("/health")
def health_check():
    return {"status": "healthy"}