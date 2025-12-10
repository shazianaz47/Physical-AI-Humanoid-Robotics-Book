"""
Qdrant vector database connection module
"""
from qdrant_client import QdrantClient
from qdrant_client.http import models
from typing import List, Dict, Any
from ..config import settings


class VectorDB:
    def __init__(self):
        self.client = QdrantClient(
            host=settings.QDRANT_HOST,
            port=settings.QDRANT_PORT
        )
        
        # Create collections if they don't exist
        self._create_collections()
    
    def _create_collections(self):
        """
        Create necessary collections for the application
        """
        # Collection for book content embeddings
        try:
            self.client.create_collection(
                collection_name="book_content",
                vectors_config=models.VectorParams(size=1536, distance=models.Distance.COSINE),
            )
        except Exception:
            # Collection likely already exists
            pass
    
    def store_embedding(self, content_id: str, content: str, embedding: List[float], metadata: Dict[str, Any] = None):
        """
        Store an embedding in the Qdrant database
        """
        if metadata is None:
            metadata = {}
        
        self.client.upsert(
            collection_name="book_content",
            points=[
                models.PointStruct(
                    id=content_id,
                    vector=embedding,
                    payload={
                        "content": content,
                        "content_id": content_id,
                        **metadata
                    }
                )
            ]
        )
    
    def search_similar(self, query_embedding: List[float], limit: int = 10) -> List[Dict[str, Any]]:
        """
        Search for similar content based on embedding
        """
        search_results = self.client.search(
            collection_name="book_content",
            query_vector=query_embedding,
            limit=limit
        )
        
        return [
            {
                "content_id": result.payload["content_id"],
                "content": result.payload["content"],
                "score": result.score
            }
            for result in search_results
        ]
    
    def delete_content(self, content_id: str):
        """
        Delete a content item from the vector database
        """
        self.client.delete(
            collection_name="book_content",
            points_selector=models.PointIdsList(
                points=[content_id]
            )
        )


# Global instance
vector_db = VectorDB()