"""
SQL Query Generator - Main Application
"""
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager

from app.core.config import settings
from app.core.database import create_tables, engine
from app.utils.logging import logger


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Handle startup and shutdown events."""
    # Startup
    logger.info("🚀 Starting SQL Query Generator...")
    create_tables()
    logger.info("✅ Database tables created")
    yield
    # Shutdown
    logger.info("🔄 Shutting down...")
    engine.dispose()


# Create FastAPI app
app = FastAPI(
    title=settings.APP_NAME,
    version=settings.APP_VERSION,
    description="Intelligent SQL Query Generator from Natural Language",
    lifespan=lifespan,
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins_list,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/")
async def root():
    """Root endpoint."""
    return {
        "name": settings.APP_NAME,
        "version": settings.APP_VERSION,
        "status": "running",
        "docs": "/docs",
        "health": "/health",
    }


@app.get("/health")
async def health_check():
    """Health check endpoint."""
    return {"status": "healthy", "database": "connected"}


# Import and include routers
from app.api.routes import generate, explain, validate, execute, history, schema

app.include_router(generate.router, prefix="/api/v1/generate", tags=["Generate"])
app.include_router(explain.router, prefix="/api/v1/explain", tags=["Explain"])
app.include_router(validate.router, prefix="/api/v1/validate", tags=["Validate"])
app.include_router(execute.router, prefix="/api/v1/execute", tags=["Execute"])
app.include_router(history.router, prefix="/api/v1/history", tags=["History"])
app.include_router(schema.router, prefix="/api/v1/schema", tags=["Schema"])