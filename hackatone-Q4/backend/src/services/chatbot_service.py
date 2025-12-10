"""
Chatbot service for handling AI interactions
"""
from typing import List, Optional, Dict, Any
from sqlalchemy.orm import Session
from openai import OpenAI
from ..config import settings
from ..models.chatbot_interaction import ChatbotInteraction
from ..models.user import User
from ..vector_db import vector_db
import uuid
import json


class ChatbotService:
    def __init__(self):
        self.openai_client = OpenAI(api_key=settings.OPENAI_API_KEY) if settings.OPENAI_API_KEY else None

    def get_answer(self, db: Session, user_id: Optional[uuid.UUID], query: str) -> Dict[str, Any]:
        """
        Get an answer from the chatbot based on the user query
        """
        if not self.openai_client:
            return {
                "response": "OpenAI configuration is missing. Chatbot functionality is disabled.",
                "source_references": [],
                "confidence_score": 0
            }

        # Search for relevant content using vector similarity
        search_results = vector_db.search_similar(query, limit=5)
        
        if not search_results:
            return {
                "response": "I couldn't find relevant content in the book to answer your question.",
                "source_references": [],
                "confidence_score": 10
            }

        # Prepare context from search results
        context = "\n\n".join([result["content"] for result in search_results])
        
        # Create a prompt with context
        prompt = f"""
        You are an AI assistant for the Physical AI & Humanoid Robotics textbook. 
        Answer the user's question based only on the content provided below.
        Do not provide information that is not contained in the context.
        If the content doesn't contain sufficient information to answer the question, say so.
        
        Context:
        {context}
        
        User's question: {query}
        """

        try:
            # Get response from OpenAI
            response = self.openai_client.chat.completions.create(
                model="gpt-3.5-turbo",
                messages=[
                    {"role": "system", "content": "You are an AI assistant for the Physical AI & Humanoid Robotics textbook. Answer questions based only on the provided context."},
                    {"role": "user", "content": prompt}
                ],
                max_tokens=500,
                temperature=0.3
            )

            answer = response.choices[0].message.content

            # Calculate confidence score based on content match
            confidence_score = min(100, max(20, len(search_results) * 20))

            # Extract source references
            source_references = [result["content_id"] for result in search_results]

            # Create interaction record
            interaction = ChatbotInteraction(
                user_id=user_id,
                query=query,
                response=answer,
                source_references=json.dumps(source_references),
                confidence_score=confidence_score
            )
            db.add(interaction)
            db.commit()

            return {
                "response": answer,
                "source_references": source_references,
                "confidence_score": confidence_score
            }
        except Exception as e:
            print(f"Error generating chatbot response: {e}")
            return {
                "response": "Sorry, I encountered an error while processing your request.",
                "source_references": [],
                "confidence_score": 0
            }

    def get_conversation_history(self, db: Session, user_id: uuid.UUID, limit: int = 10) -> List[ChatbotInteraction]:
        """
        Get conversation history for a specific user
        """
        return (
            db.query(ChatbotInteraction)
            .filter(ChatbotInteraction.user_id == user_id)
            .order_by(ChatbotInteraction.timestamp.desc())
            .limit(limit)
            .all()
        )

    def validate_query(self, query: str) -> bool:
        """
        Validate if the query is appropriate for the chatbot
        """
        # Basic validation
        if not query or len(query.strip()) < 3:
            return False
        
        # Check for potentially harmful content (basic validation)
        harmful_keywords = ["injection", "drop table", "exec", "delete", "drop database"]
        query_lower = query.lower()
        for keyword in harmful_keywords:
            if keyword in query_lower:
                return False
        
        return True