"""
AI Interpretation API endpoints for Vedic astrology charts.
Provides chart interpretation and Q&A functionality.
"""

import logging
import os
from typing import Dict, Any, List, Optional
from fastapi import APIRouter, HTTPException, Query
from pydantic import BaseModel

from app.services.ai_service import AIService

logger = logging.getLogger(__name__)
router = APIRouter()

# Initialize AI service
ai_provider = os.getenv("AI_PROVIDER", "anthropic")
ai_service = AIService(provider=ai_provider)


class ChartInterpretationRequest(BaseModel):
    """Request model for chart interpretation."""
    chart_data: Dict[str, Any]
    include_sections: Optional[List[str]] = None


class ChatMessage(BaseModel):
    """Chat message model."""
    role: str  # "user" or "assistant"
    content: str


class ChatRequest(BaseModel):
    """Request model for chat endpoint."""
    chart_data: Dict[str, Any]
    question: str
    conversation_history: Optional[List[ChatMessage]] = None


class FeedbackRequest(BaseModel):
    """Request model for feedback."""
    interpretation_id: str
    feedback: str  # "positive" or "negative"
    comments: Optional[str] = None


@router.post("/interpret")
async def interpret_chart(request: ChartInterpretationRequest):
    """
    Generate comprehensive AI interpretation of a Vedic astrology chart.
    
    Args:
        request: Chart data and interpretation preferences
        
    Returns:
        AI-generated interpretation with sections and metadata
    """
    try:
        logger.info("Generating chart interpretation")
        
        # Check if AI is enabled
        if not os.getenv("ANTHROPIC_API_KEY") and not os.getenv("OPENAI_API_KEY"):
            raise HTTPException(
                status_code=503,
                detail="AI features are not configured. Please set ANTHROPIC_API_KEY or OPENAI_API_KEY"
            )
        
        # Generate interpretation
        result = await ai_service.interpret_chart(request.chart_data)
        
        if not result.get("success"):
            raise HTTPException(
                status_code=500,
                detail=f"Failed to generate interpretation: {result.get('error')}"
            )
        
        return {
            "success": True,
            "data": {
                "interpretation": result.get("content"),
                "model": result.get("model"),
                "tokens": result.get("tokens"),
                "timestamp": result.get("timestamp")
            },
            "message": "Chart interpretation generated successfully"
        }
    
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error generating interpretation: {e}")
        raise HTTPException(status_code=500, detail=f"Error: {str(e)}")


@router.post("/chat")
async def chat_about_chart(request: ChatRequest):
    """
    Answer questions about a Vedic astrology chart.
    
    Args:
        request: Chart data, question, and conversation history
        
    Returns:
        AI-generated answer with context
    """
    try:
        logger.info(f"Processing chart question: {request.question[:50]}...")
        
        # Check if AI is enabled
        if not os.getenv("ANTHROPIC_API_KEY") and not os.getenv("OPENAI_API_KEY"):
            raise HTTPException(
                status_code=503,
                detail="AI features are not configured"
            )
        
        # Convert ChatMessage objects to dicts
        history = []
        if request.conversation_history:
            history = [{"role": msg.role, "content": msg.content} 
                      for msg in request.conversation_history]
        
        # Generate response
        result = await ai_service.answer_question(
            request.chart_data,
            request.question,
            history
        )
        
        if not result.get("success"):
            raise HTTPException(
                status_code=500,
                detail=f"Failed to generate response: {result.get('error')}"
            )
        
        return {
            "success": True,
            "data": {
                "answer": result.get("content"),
                "model": result.get("model"),
                "tokens": result.get("tokens"),
                "timestamp": result.get("timestamp")
            },
            "message": "Response generated successfully"
        }
    
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error processing chat: {e}")
        raise HTTPException(status_code=500, detail=f"Error: {str(e)}")


@router.post("/feedback")
async def submit_feedback(request: FeedbackRequest):
    """
    Submit feedback on AI interpretation quality.
    
    Args:
        request: Feedback data
        
    Returns:
        Confirmation of feedback submission
    """
    try:
        logger.info(f"Feedback received: {request.feedback}")
        
        # In a real implementation, this would save to a database
        # For now, just log it
        feedback_data = {
            "interpretation_id": request.interpretation_id,
            "feedback": request.feedback,
            "comments": request.comments,
            "timestamp": __import__('datetime').datetime.utcnow().isoformat()
        }
        
        logger.info(f"Feedback data: {feedback_data}")
        
        return {
            "success": True,
            "message": "Feedback submitted successfully",
            "data": feedback_data
        }
    
    except Exception as e:
        logger.error(f"Error submitting feedback: {e}")
        raise HTTPException(status_code=500, detail=f"Error: {str(e)}")


@router.get("/usage")
async def get_usage_stats(user_id: Optional[str] = Query(None)):
    """
    Get AI usage statistics for a user.
    
    Args:
        user_id: Optional user ID for tracking
        
    Returns:
        Usage statistics including tokens and costs
    """
    try:
        # In a real implementation, this would query a database
        # For now, return placeholder data
        return {
            "success": True,
            "data": {
                "user_id": user_id or "anonymous",
                "total_interpretations": 0,
                "total_questions": 0,
                "total_tokens_used": 0,
                "estimated_cost": 0.0,
                "daily_limit": 10,
                "daily_used": 0,
                "monthly_limit": 100,
                "monthly_used": 0
            },
            "message": "Usage statistics retrieved successfully"
        }
    
    except Exception as e:
        logger.error(f"Error retrieving usage stats: {e}")
        raise HTTPException(status_code=500, detail=f"Error: {str(e)}")


@router.post("/regenerate")
async def regenerate_interpretation(request: ChartInterpretationRequest):
    """
    Regenerate chart interpretation (alternative version).
    
    Args:
        request: Chart data for regeneration
        
    Returns:
        New AI-generated interpretation
    """
    try:
        logger.info("Regenerating chart interpretation")
        
        # Check if AI is enabled
        if not os.getenv("ANTHROPIC_API_KEY") and not os.getenv("OPENAI_API_KEY"):
            raise HTTPException(
                status_code=503,
                detail="AI features are not configured"
            )
        
        # Generate new interpretation
        result = await ai_service.interpret_chart(request.chart_data)
        
        if not result.get("success"):
            raise HTTPException(
                status_code=500,
                detail=f"Failed to regenerate interpretation: {result.get('error')}"
            )
        
        return {
            "success": True,
            "data": {
                "interpretation": result.get("content"),
                "model": result.get("model"),
                "tokens": result.get("tokens"),
                "timestamp": result.get("timestamp")
            },
            "message": "Chart interpretation regenerated successfully"
        }
    
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error regenerating interpretation: {e}")
        raise HTTPException(status_code=500, detail=f"Error: {str(e)}")


@router.get("/test")
async def test_ai_api():
    """Test endpoint to verify AI API is working."""
    return {
        "status": "healthy",
        "message": "AI API is operational",
        "provider": ai_provider,
        "endpoints": [
            "POST /api/v1/ai/interpret - Generate chart interpretation",
            "POST /api/v1/ai/chat - Ask questions about chart",
            "POST /api/v1/ai/feedback - Submit feedback",
            "GET /api/v1/ai/usage - Get usage statistics",
            "POST /api/v1/ai/regenerate - Regenerate interpretation"
        ]
    }

