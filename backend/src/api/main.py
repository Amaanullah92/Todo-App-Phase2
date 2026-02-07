"""
FastAPI application initialization and configuration.

This module provides:
- FastAPI app instance with metadata
- CORS middleware configuration
- Database lifespan event integration
- Global error handling middleware
- Health check endpoint
- OpenAPI documentation configuration
- Startup validation for required environment variables
"""

# Load environment variables from .env file FIRST
from dotenv import load_dotenv
load_dotenv()

import logging
import os
from typing import Any

from fastapi import FastAPI, Request, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from sqlalchemy.exc import SQLAlchemyError

from backend.src.database.connection import lifespan
from backend.src.api.routes import tasks


# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s"
)
logger = logging.getLogger(__name__)


# Create FastAPI application instance
app = FastAPI(
    title="Todo Task API",
    description="RESTful API for managing todo tasks with user-scoped data isolation",
    version="1.0.0",
    lifespan=lifespan,  # Integrate database connection lifecycle
    docs_url="/docs",  # Swagger UI at /docs
    redoc_url="/redoc",  # ReDoc at /redoc
    openapi_url="/openapi.json"  # OpenAPI schema at /openapi.json
)


# T030: Startup event to verify required environment variables
@app.on_event("startup")
async def verify_environment_variables():
    """
    Verify that all required environment variables are set on application startup.

    This function checks for:
    - BETTER_AUTH_SECRET: Required for JWT token verification

    Raises:
        RuntimeError: If any required environment variable is missing

    Security:
        - Never logs the actual secret value
        - Fails fast if configuration is incomplete
        - Provides clear error messages for troubleshooting
    """
    logger.info("Verifying required environment variables...")

    # Check for BETTER_AUTH_SECRET
    better_auth_secret = os.getenv("BETTER_AUTH_SECRET")
    if not better_auth_secret:
        error_msg = (
            "BETTER_AUTH_SECRET environment variable is not set. "
            "This secret is required for JWT token verification and must match "
            "the secret used by Better Auth in the frontend. "
            "Please set this variable in your .env file or environment."
        )
        logger.error(error_msg)
        raise RuntimeError(error_msg)

    logger.info("✓ BETTER_AUTH_SECRET is configured")
    logger.info("All required environment variables are present")


# Configure CORS middleware (allow all origins for development)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Allow all origins (restrict in production)
    allow_credentials=True,
    allow_methods=["*"],  # Allow all HTTP methods
    allow_headers=["*"],  # Allow all headers
)


# Global exception handler for all unhandled exceptions
@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception) -> JSONResponse:
    """
    Global exception handler for all unhandled exceptions.

    Catches any exception not handled by specific handlers and returns
    a consistent error response format.

    Args:
        request: The incoming request that caused the exception
        exc: The exception that was raised

    Returns:
        JSONResponse: Structured error response with 500 status code

    Logs:
        - Error message with request details for debugging
        - Full exception traceback for investigation
    """
    logger.error(
        f"Unhandled exception: {type(exc).__name__}: {str(exc)} | "
        f"Path: {request.url.path} | Method: {request.method}",
        exc_info=True
    )

    return JSONResponse(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        content={"detail": "Internal server error"}
    )


# Database error handler for SQLAlchemy exceptions
@app.exception_handler(SQLAlchemyError)
async def database_exception_handler(
    request: Request,
    exc: SQLAlchemyError
) -> JSONResponse:
    """
    Exception handler for database-related errors.

    Catches SQLAlchemy exceptions (connection errors, query errors, etc.)
    and returns a consistent error response.

    Args:
        request: The incoming request that caused the exception
        exc: The SQLAlchemy exception that was raised

    Returns:
        JSONResponse: Structured error response with 500 status code

    Logs:
        - Database error details for debugging
        - Request path and method for context
    """
    logger.error(
        f"Database error: {type(exc).__name__}: {str(exc)} | "
        f"Path: {request.url.path} | Method: {request.method}",
        exc_info=True
    )

    return JSONResponse(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        content={"detail": "Database error occurred"}
    )


# Health check endpoint
@app.get(
    "/health",
    tags=["Health"],
    summary="Health check endpoint",
    description="Returns the health status of the API service",
    response_description="Service health status",
    status_code=status.HTTP_200_OK
)
async def health_check() -> dict[str, str]:
    """
    Health check endpoint for monitoring and load balancers.

    Returns:
        dict: Health status with "status" key set to "healthy"

    Example:
        GET /health
        Response: {"status": "healthy"}
    """
    return {"status": "healthy"}


# Root endpoint (optional - redirects to docs)
@app.get(
    "/",
    tags=["Root"],
    summary="API root endpoint",
    description="Returns API information and links to documentation",
    response_description="API metadata"
)
async def root() -> dict[str, Any]:
    """
    Root endpoint providing API information.

    Returns:
        dict: API metadata with title, version, and documentation links

    Example:
        GET /
        Response: {
            "title": "Todo Task API",
            "version": "1.0.0",
            "docs": "/docs",
            "openapi": "/openapi.json"
        }
    """
    return {
        "title": "Todo Task API",
        "version": "1.0.0",
        "description": "RESTful API for managing todo tasks",
        "docs": "/docs",
        "redoc": "/redoc",
        "openapi": "/openapi.json"
    }


# Register task routes
app.include_router(
    tasks.router,
    prefix="/api",
    tags=["Tasks"]
)
