"""Main FastAPI application for Chandrahoro Vedic Horoscope Chart Pack."""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
import logging

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Create FastAPI app
app = FastAPI(
    title="Chandrahoro API",
    description="Vedic Horoscope Chart Pack Application - Astronomical calculations and chart generation",
    version="0.1.0",
    docs_url="/docs",
    redoc_url="/redoc",
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:3000",
        "http://localhost:3001",
        "http://localhost:3002",
        "http://localhost:3003",
        "http://localhost:3004",
        "http://localhost:3005",
        "http://localhost:3006",
        "http://localhost:3007",
        "http://localhost:8000",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/")
async def root():
    """Root endpoint."""
    return {
        "message": "Chandrahoro API",
        "version": "0.1.0",
        "docs": "/docs",
        "status": "operational"
    }


@app.get("/health")
async def health_check():
    """Health check endpoint for monitoring."""
    return {
        "status": "healthy",
        "service": "chandrahoro-api",
        "version": "0.1.0"
    }


@app.get("/api/v1/health")
async def api_health_check():
    """API v1 health check."""
    return {
        "status": "healthy",
        "api_version": "v1"
    }


# Include API routers
from app.api.v1 import chart, locations, transits
# from app.api.v1 import transits  # Will be added as we build endpoints

app.include_router(chart.router, prefix="/api/v1/chart", tags=["charts"])
app.include_router(locations.router, prefix="/api/v1/locations", tags=["locations"])
app.include_router(transits.router, prefix="/api/v1", tags=["transits"])


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=8000,
        reload=True,
        log_level="info"
    )