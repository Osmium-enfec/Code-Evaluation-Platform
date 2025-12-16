"""FastAPI application initialization and configuration."""
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
import logging

from api.config import get_settings
from api.routers import (
    submissions_router,
    users_router,
    repositories_router,
    health_router,
)
from core import Base, engine

logger = logging.getLogger(__name__)


def create_app() -> FastAPI:
    """
    Create and configure FastAPI application.

    Sets up middleware, routes, and database initialization.
    """
    settings = get_settings()

    app = FastAPI(
        title=settings.app_name,
        version=settings.app_version,
        debug=settings.debug,
    )

    # Create database tables (in production, use Alembic migrations)
    Base.metadata.create_all(bind=engine)

    # CORS middleware
    app.add_middleware(
        CORSMiddleware,
        allow_origins=["*"],  # Configure appropriately for production
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    # Include routers
    app.include_router(health_router)
    app.include_router(users_router)
    app.include_router(repositories_router)
    app.include_router(submissions_router)

    @app.on_event("startup")
    async def startup_event() -> None:
        """Initialize on startup."""
        logger.info(f"Starting {settings.app_name} v{settings.app_version}")

    @app.on_event("shutdown")
    async def shutdown_event() -> None:
        """Cleanup on shutdown."""
        logger.info("Shutting down application")

    return app


# Application instance
app = create_app()


if __name__ == "__main__":
    import uvicorn
    settings = get_settings()
    uvicorn.run(
        "api.main:app",
        host=settings.api_host,
        port=settings.api_port,
        workers=1,  # Use 1 for development, increase for production
        reload=settings.debug,
    )
