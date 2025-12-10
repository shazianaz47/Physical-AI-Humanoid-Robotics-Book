"""
Chatbot API endpoints
"""
from fastapi import APIRouter, Depends, HTTPException
from typing import List, Optional
from sqlalchemy.orm import Session
import uuid
from pydantic import BaseModel, Field

from ..database import get_db
from ..services.rag_service import RAGService
from ..services.chatbot_service import ChatbotService
from ..auth import get_current_user
from ..utils.logging import get_logger

# Create a logger for this module
logger = get_logger(__name__)

router = APIRouter()


class ChatQueryRequest(BaseModel):
    query: str = Field(..., min_length=1, max_length=1000)


class ChatResponse(BaseModel):
    response: str
    source_references: List[str]
    confidence_score: int  # 0-100


@router.post("/query", response_model=ChatResponse)
async def chatbot_query(
    request: ChatQueryRequest,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    """
    Query the RAG chatbot
    """
    try:
        # Validate the query
        service = ChatbotService()
        if not service.validate_query(request.query):
            raise HTTPException(status_code=400, detail="Invalid query")
        
        # Extract user ID from current user (in a real system, this would be the actual user ID)
        user_id_str = current_user.get("user_id")
        user_id = uuid.UUID(user_id_str) if user_id_str and user_id_str != "None" else None
        
        # Get response from chatbot service
        result = service.get_answer(
            db=db,
            user_id=user_id,
            query=request.query
        )
        
        logger.info(f"Chatbot query processed for user {current_user.get('email')}")
        
        return ChatResponse(
            response=result["response"],
            source_references=result["source_references"],
            confidence_score=result["confidence_score"]
        )
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error processing chatbot query: {str(e)}")
        raise HTTPException(status_code=500, detail="Internal server error")


@router.get("/history")
async def get_chat_history(
    limit: int = 10,
    db: Session = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    """
    Get conversation history for the current user
    """
    try:
        service = ChatbotService()
        
        # Extract user ID from current user
        user_id_str = current_user.get("user_id")
        if not user_id_str or user_id_str == "None":
            raise HTTPException(status_code=400, detail="User not properly authenticated")
        
        user_id = uuid.UUID(user_id_str)
        
        history = service.get_conversation_history(db, user_id, limit)
        
        logger.info(f"Retrieved chat history for user {current_user.get('email')}")
        
        return history
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error retrieving chat history: {str(e)}")
        raise HTTPException(status_code=500, detail="Internal server error")