"""OpenAI API client."""

from typing import Optional
from openai import AsyncOpenAI
from .base_client import BaseModelClient


class OpenAIClient(BaseModelClient):
    """Client for OpenAI API."""
    
    def __init__(self, api_key: str, config: dict):
        super().__init__(api_key, config)
        self.client = AsyncOpenAI(api_key=api_key)
    
    async def query_async(
        self, 
        tweet_conversation: str,
        max_retries: int = 2
    ) -> Optional[str]:
        """Query GPT model asynchronously."""
        try:
            full_prompt = self._build_prompt(tweet_conversation)
            
            response = await self.client.chat.completions.create(
                model=self.config['parameters']['model'],
                messages=[
                    {"role": "user", "content": full_prompt}
                ]
            )
            
            print("[OpenAI] Response received")
            return response.choices[0].message.content
            
        except Exception as e:
            print(f"[OpenAI] Error: {e}")
            return None
