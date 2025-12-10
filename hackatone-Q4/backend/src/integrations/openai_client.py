"""
OpenAI integration module for chatbot responses
"""
import asyncio
from typing import List, Dict, Any, Optional
from openai import AsyncOpenAI
from ..config import settings
from ..utils.logging import get_logger


logger = get_logger(__name__)


class OpenAIClient:
    def __init__(self):
        if settings.OPENAI_API_KEY:
            self.client = AsyncOpenAI(api_key=settings.OPENAI_API_KEY)
            self.enabled = True
        else:
            self.client = None
            self.enabled = False

    async def generate_response(
        self,
        prompt: str,
        model: str = "gpt-3.5-turbo",
        max_tokens: int = 500,
        temperature: float = 0.3
    ) -> Optional[Dict[str, Any]]:
        """
        Generate a response from OpenAI based on the provided prompt
        """
        if not self.enabled:
            logger.warning("OpenAI API key not configured")
            return None

        try:
            response = await self.client.chat.completions.create(
                model=model,
                messages=[
                    {"role": "system", "content": "You are an AI assistant for the Physical AI & Humanoid Robotics textbook. Answer questions based only on the provided context."},
                    {"role": "user", "content": prompt}
                ],
                max_tokens=max_tokens,
                temperature=temperature
            )

            return {
                "response": response.choices[0].message.content,
                "model": response.model,
                "usage": {
                    "prompt_tokens": response.usage.prompt_tokens,
                    "completion_tokens": response.usage.completion_tokens,
                    "total_tokens": response.usage.total_tokens
                }
            }
        except Exception as e:
            logger.error(f"Error generating response from OpenAI: {str(e)}")
            return None

    async def generate_embeddings(
        self,
        texts: List[str],
        model: str = "text-embedding-3-small"
    ) -> Optional[List[List[float]]]:
        """
        Generate embeddings for the provided texts
        """
        if not self.enabled:
            logger.warning("OpenAI API key not configured")
            return None

        try:
            response = await self.client.embeddings.create(
                input=texts,
                model=model
            )

            # Extract embeddings from response
            embeddings = [data.embedding for data in response.data]
            return embeddings
        except Exception as e:
            logger.error(f"Error generating embeddings from OpenAI: {str(e)}")
            return None

    async def moderate_content(self, content: str) -> Optional[Dict[str, Any]]:
        """
        Moderate content using OpenAI's moderation API
        """
        if not self.enabled:
            logger.warning("OpenAI API key not configured")
            return None

        try:
            response = await self.client.moderations.create(input=content)
            return response.results[0].model_dump()
        except Exception as e:
            logger.error(f"Error moderating content with OpenAI: {str(e)}")
            return None


# Global instance
openai_client = OpenAIClient()


# Synchronous wrapper functions for compatibility with existing code
def generate_response_sync(
    prompt: str,
    model: str = "gpt-3.5-turbo",
    max_tokens: int = 500,
    temperature: float = 0.3
) -> Optional[Dict[str, Any]]:
    """
    Synchronous wrapper for generating response
    """
    try:
        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)
        result = loop.run_until_complete(
            openai_client.generate_response(prompt, model, max_tokens, temperature)
        )
        loop.close()
        return result
    except Exception as e:
        logger.error(f"Error in sync generate_response: {str(e)}")
        return None


def generate_embeddings_sync(
    texts: List[str],
    model: str = "text-embedding-3-small"
) -> Optional[List[List[float]]]:
    """
    Synchronous wrapper for generating embeddings
    """
    try:
        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)
        result = loop.run_until_complete(
            openai_client.generate_embeddings(texts, model)
        )
        loop.close()
        return result
    except Exception as e:
        logger.error(f"Error in sync generate_embeddings: {str(e)}")
        return None