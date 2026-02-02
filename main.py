"""
Smart Router Service - Main Application Entry Point

This service provides intelligent routing for AI inference requests,
selecting optimal downstream services based on user tier, cost, and latency.
"""
import logging
import os
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from routes.health import health_router
from routes.asr import router as asr_router
from routes.tts import router as tts_router
from routes.nmt import router as nmt_router

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s"
)
logger = logging.getLogger(__name__)

# Environment configuration
CORS_ORIGINS = os.getenv("CORS_ORIGINS", "*").split(",")


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifespan manager for startup and shutdown."""
    logger.info("Starting Smart Router Service...")
    
    # Minimal startup - no DB/Redis needed (using in-memory mock data)
    logger.info("Smart Router Service started successfully (simplified mode)")
    
    yield
    
    # Cleanup on shutdown
    logger.info("Shutting down Smart Router Service...")
    logger.info("Smart Router Service shutdown complete")


# Create FastAPI application with OpenAPI metadata
app = FastAPI(
    title="Smart Router Service",
    description="""Intelligent routing service for AI inference requests.

## Features
- **ASR Routing**: Automatic Speech Recognition service selection
- **TTS Routing**: Text-to-Speech service selection  
- **NMT Routing**: Neural Machine Translation service selection

## User Tiers
- **free**: Basic round-robin load balancing
- **tenant_paid**: Advanced routing with cost/latency/accuracy optimization

## API Version
All endpoints are prefixed with `/api/v1/`.
    """,
    version="1.0.0",
    lifespan=lifespan,
    openapi_tags=[
        {"name": "ASR", "description": "Automatic Speech Recognition endpoints"},
        {"name": "TTS", "description": "Text-to-Speech endpoints"},
        {"name": "NMT", "description": "Neural Machine Translation endpoints"},
        {"name": "Health", "description": "Health check and monitoring endpoints"},
    ]
)

# Add CORS middleware only
app.add_middleware(
    CORSMiddleware,
    allow_origins=CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers (routers already have /api/v1 prefix defined)
app.include_router(health_router)
app.include_router(asr_router)
app.include_router(tts_router)
app.include_router(nmt_router)


@app.get("/", summary="Service Info", description="Returns basic service information and available API versions.")
async def root():
    """Root endpoint."""
    return {
        "service": "smart-router-service",
        "message": "Smart Router Service",
        "version": "1.0.0"
    }


if __name__ == "__main__":
    import uvicorn
    
    port = int(os.getenv("PORT", "8090"))
    host = os.getenv("HOST", "0.0.0.0")
    
    uvicorn.run(
        "main:app",
        host=host,
        port=port,
        reload=os.getenv("DEBUG", "false").lower() == "true"
    )
