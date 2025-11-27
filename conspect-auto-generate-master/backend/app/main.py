"""Main FastAPI application."""

import logging
from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.config import get_settings
from app.database import get_db_connection
from app.api import notes, health, auth, videos, admin, transcriptions

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)


@asynccontextmanager
async def lifespan(app: FastAPI):
    """
    Application lifespan manager.

    Handles startup and shutdown events.
    """
    # Startup
    settings = get_settings()
    db_connection = get_db_connection()
    db_connection.initialize()
    print(f"🚀 iSay backend started on {settings.app_host}:{settings.app_port}")

    yield

    # Shutdown
    db_connection.close()
    print("👋 iSay backend shutdown complete")


def create_application() -> FastAPI:
    """
    Create and configure FastAPI application.

    Returns:
        Configured FastAPI instance
    """
    settings = get_settings()

    app = FastAPI(
        title="iSay API",
        description="Professional lecture notes generation service",
        version="1.0.0",
        lifespan=lifespan
    )

    # Configure CORS
    # Handle wildcard CORS
    cors_origins = settings.cors_origins_list
    if cors_origins == ["*"]:
        allow_origins = ["*"]
        allow_credentials = False
    else:
        allow_origins = cors_origins
        allow_credentials = True

    app.add_middleware(
        CORSMiddleware,
        allow_origins=allow_origins,
        allow_credentials=allow_credentials,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    # Include routers
    app.include_router(health.router)
    app.include_router(auth.router)
    app.include_router(videos.router)
    app.include_router(admin.router)
    app.include_router(transcriptions.router)
    app.include_router(notes.router)  # Keep for backward compatibility

    return app


# Create application instance
app = create_application()


if __name__ == "__main__":
    import uvicorn
    settings = get_settings()

    uvicorn.run(
        "app.main:app",
        host=settings.app_host,
        port=settings.app_port,
        reload=False
    )

