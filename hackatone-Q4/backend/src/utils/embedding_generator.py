"""
Embedding generation functionality for book content
"""
from typing import List
from openai import OpenAI
from ..config import settings
from ..models.book_content import BookContent
from ..vector_db import vector_db
from sqlalchemy.orm import Session
import uuid


def generate_embeddings_for_content(db: Session, content: BookContent) -> bool:
    """
    Generate and store embeddings for a single piece of content
    """
    if not settings.OPENAI_API_KEY:
        print("OpenAI API key not configured, skipping embedding generation")
        return False

    openai_client = OpenAI(api_key=settings.OPENAI_API_KEY)

    try:
        # Create embedding for the content
        response = openai_client.embeddings.create(
            input=content.content,
            model="text-embedding-3-small"
        )
        embedding = response.data[0].embedding

        # Store in vector database
        vector_db.store_embedding(
            content_id=str(content.id),
            content=content.content,
            embedding=embedding,
            metadata={
                "title": content.title,
                "type": content.content_type,
                "level": content.level
            }
        )

        print(f"Successfully generated embedding for content {content.id}")
        return True
    except Exception as e:
        print(f"Error generating embedding for content {content.id}: {str(e)}")
        return False


def generate_embeddings_for_all_content(db: Session, batch_size: int = 10) -> int:
    """
    Generate embeddings for all book content in batches
    """
    if not settings.OPENAI_API_KEY:
        print("OpenAI API key not configured, skipping embedding generation")
        return 0

    openai_client = OpenAI(api_key=settings.OPENAI_API_KEY)

    # Get all content from the database
    all_content = db.query(BookContent).all()
    
    success_count = 0
    
    # Process in batches to avoid overwhelming the API
    for i in range(0, len(all_content), batch_size):
        batch = all_content[i:i + batch_size]
        
        # Prepare all content for embedding in this batch
        content_texts = [item.content for item in batch]
        
        try:
            # Generate embeddings for the batch
            response = openai_client.embeddings.create(
                input=content_texts,
                model="text-embedding-3-small"
            )
            
            # Store each embedding in the vector database
            for content, embedding_data in zip(batch, response.data):
                embedding = embedding_data.embedding
                
                vector_db.store_embedding(
                    content_id=str(content.id),
                    content=content.content,
                    embedding=embedding,
                    metadata={
                        "title": content.title,
                        "type": content.content_type,
                        "level": content.level
                    }
                )
                
                success_count += 1
                print(f"Successfully generated embedding for content {content.id}")
                
        except Exception as e:
            print(f"Error generating embeddings for batch starting at index {i}: {str(e)}")
            # Continue with the next batch even if one fails
    
    return success_count


def update_embedding_for_content(db: Session, content_id: uuid.UUID) -> bool:
    """
    Update embedding for a specific piece of content
    """
    if not settings.OPENAI_API_KEY:
        print("OpenAI API key not configured, skipping embedding update")
        return False

    openai_client = OpenAI(api_key=settings.OPENAI_API_KEY)

    # Get the content from the database
    content = db.query(BookContent).filter(BookContent.id == content_id).first()
    
    if not content:
        print(f"Content with ID {content_id} not found")
        return False

    try:
        # Create new embedding for the content
        response = openai_client.embeddings.create(
            input=content.content,
            model="text-embedding-3-small"
        )
        embedding = response.data[0].embedding

        # Update in vector database
        vector_db.store_embedding(
            content_id=str(content.id),
            content=content.content,
            embedding=embedding,
            metadata={
                "title": content.title,
                "type": content.content_type,
                "level": content.level
            }
        )

        print(f"Successfully updated embedding for content {content.id}")
        return True
    except Exception as e:
        print(f"Error updating embedding for content {content.id}: {str(e)}")
        return False


def delete_embedding_for_content(content_id: str) -> bool:
    """
    Delete embedding for a specific piece of content
    """
    try:
        # Remove from vector database
        vector_db.delete_content(content_id)
        print(f"Successfully deleted embedding for content {content_id}")
        return True
    except Exception as e:
        print(f"Error deleting embedding for content {content_id}: {str(e)}")
        return False