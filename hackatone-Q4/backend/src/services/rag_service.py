"""
RAG (Retrieval-Augmented Generation) service for the chatbot
"""
from typing import List, Dict, Any
from openai import OpenAI
from ..config import settings
from ..vector_db import vector_db
import uuid


class RAGService:
    def __init__(self):
        self.openai_client = OpenAI(api_key=settings.OPENAI_API_KEY) if settings.OPENAI_API_KEY else None

    def retrieve_relevant_content(self, query: str, top_k: int = 5) -> List[Dict[str, Any]]:
        """
        Retrieve relevant content from the vector database based on the query
        """
        if not self.openai_client:
            return []

        try:
            # Get embedding for the query
            response = self.openai_client.embeddings.create(
                input=query,
                model="text-embedding-3-small"
            )
            query_embedding = response.data[0].embedding

            # Search in vector database
            results = vector_db.search_similar(query_embedding, limit=top_k)
            return results
        except Exception as e:
            print(f"Error in RAG retrieval: {e}")
            return []

    def generate_response(self, query: str, context: str) -> str:
        """
        Generate a response using the OpenAI API with the provided context
        """
        if not self.openai_client:
            return "OpenAI configuration is missing. RAG functionality is disabled."

        try:
            prompt = f"""
            You are an AI assistant for the Physical AI & Humanoid Robotics textbook. 
            Answer the user's question based only on the content provided in the context.
            Do not provide information that is not contained in the context.
            If the context doesn't contain sufficient information to answer the question, say so.
            
            Context:
            {context}
            
            User's question: {query}
            """

            response = self.openai_client.chat.completions.create(
                model="gpt-3.5-turbo",
                messages=[
                    {"role": "system", "content": "You are an AI assistant for the Physical AI & Humanoid Robotics textbook. Answer questions based only on the provided context."},
                    {"role": "user", "content": prompt}
                ],
                max_tokens=500,
                temperature=0.3
            )

            return response.choices[0].message.content
        except Exception as e:
            print(f"Error in RAG generation: {e}")
            return "Sorry, I encountered an error while generating a response."

    def answer_query(self, query: str, top_k: int = 5) -> Dict[str, Any]:
        """
        Complete RAG pipeline: retrieve relevant content and generate response
        """
        # Retrieve relevant content
        retrieved_content = self.retrieve_relevant_content(query, top_k)
        
        if not retrieved_content:
            return {
                "response": "I couldn't find relevant content in the book to answer your question.",
                "source_references": [],
                "confidence_score": 0
            }

        # Combine content for context
        context = "\n\n".join([item["content"] for item in retrieved_content])
        
        # Generate response
        response = self.generate_response(query, context)
        
        # Calculate confidence based on number of relevant results
        # More results generally mean higher confidence
        confidence_score = min(100, max(10, len(retrieved_content) * 20))
        
        # Extract source references
        source_references = [item["content_id"] for item in retrieved_content]

        return {
            "response": response,
            "source_references": source_references,
            "confidence_score": confidence_score
        }

    def calculate_confidence(self, response: str, query: str, retrieved_content: List[Dict[str, Any]]) -> float:
        """
        Calculate confidence score for the response based on various factors
        """
        # Base confidence on number of retrieved sources
        base_confidence = min(1.0, len(retrieved_content) * 0.25)
        
        # Check if response is related to query (simple keyword matching)
        query_words = set(query.lower().split())
        response_words = set(response.lower().split())
        overlap = len(query_words.intersection(response_words))
        relevance_score = overlap / len(query_words) if query_words else 0
        
        # Combine scores
        confidence = (base_confidence + relevance_score) / 2.0
        return min(1.0, confidence) * 100  # Convert to percentage