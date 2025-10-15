"""Location search API endpoints."""

from typing import List, Dict, Any
import logging

from fastapi import APIRouter, HTTPException, Query

logger = logging.getLogger(__name__)

router = APIRouter()


@router.get("/search")
async def search_locations(
    q: str = Query(..., description="Search query for location (city, state, country)")
) -> Dict[str, Any]:
    """
    Search for locations by name.

    Args:
        q: Search query string

    Returns:
        List of matching locations with coordinates and timezone info
    """
    try:
        logger.info(f"Searching locations for query: {q}")

        # Mock location data for now - in production, integrate with GeoNames API
        mock_locations = [
            {
                "name": "New Delhi, Delhi, India",
                "latitude": 28.6139,
                "longitude": 77.2090,
                "timezone": "Asia/Kolkata",
                "country": "India",
                "admin1": "Delhi",
                "population": 28514000
            },
            {
                "name": "Mumbai, Maharashtra, India",
                "latitude": 19.0760,
                "longitude": 72.8777,
                "timezone": "Asia/Kolkata",
                "country": "India",
                "admin1": "Maharashtra",
                "population": 20411000
            },
            {
                "name": "Bangalore, Karnataka, India",
                "latitude": 12.9716,
                "longitude": 77.5946,
                "timezone": "Asia/Kolkata",
                "country": "India",
                "admin1": "Karnataka",
                "population": 8443675
            },
            {
                "name": "New York, New York, United States",
                "latitude": 40.7128,
                "longitude": -74.0060,
                "timezone": "America/New_York",
                "country": "United States",
                "admin1": "New York",
                "population": 8336817
            },
            {
                "name": "London, England, United Kingdom",
                "latitude": 51.5074,
                "longitude": -0.1278,
                "timezone": "Europe/London",
                "country": "United Kingdom",
                "admin1": "England",
                "population": 8982000
            }
        ]

        # Simple search filter - in production, use proper search algorithm
        query_lower = q.lower()
        filtered_locations = [
            loc for loc in mock_locations
            if query_lower in loc["name"].lower()
        ]

        logger.info(f"Found {len(filtered_locations)} locations for query: {q}")

        return {
            "success": True,
            "query": q,
            "results": filtered_locations,
            "count": len(filtered_locations)
        }

    except Exception as e:
        logger.error(f"Error searching locations: {e}")
        raise HTTPException(
            status_code=500,
            detail=f"Error searching locations: {str(e)}"
        )


@router.get("/test")
async def test_locations_api():
    """Test endpoint to verify locations API is working."""
    return {
        "status": "healthy",
        "message": "Locations API is operational",
        "endpoints": [
            "GET /api/v1/locations/search?q={query} - Search for locations",
            "GET /api/v1/locations/test - This test endpoint"
        ]
    }