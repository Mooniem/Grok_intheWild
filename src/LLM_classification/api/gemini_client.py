"""Google Gemini API client with context caching."""

import asyncio
from typing import Optional
from google import genai
from google.genai import types
from .base_client import BaseModelClient


class GeminiClient(BaseModelClient):
    """Client for Google Gemini API with context caching support."""
    
    def __init__(self, api_key: str, config: dict):
        super().__init__(api_key, config)
        self.client = genai.Client(api_key=api_key)
        self._cached_content = None
    
    async def create_cache(self, force_recreate: bool = False) -> Optional[any]:
        """Create or retrieve cached content for Gemini API."""
        if self._cached_content and not force_recreate:
            print(f"[Cache] Using existing cache: {self._cached_content.name}")
            return self._cached_content
        
        try:
            system_message = self.config.get('system_message', '')
            
            # Only cache if message is substantial (>32K chars ≈ 8K tokens)
            if len(system_message) < 32000:
                print(f"[Cache] System message too short for caching benefit.")
                return None
            
            print(f"[Cache] Creating new context cache...")
            
            loop = asyncio.get_event_loop()
            cached_content = await loop.run_in_executor(
                None,
                lambda: self.client.caches.create(
                    model=self.config['parameters']['model'],
                    config=types.CreateCachedContentConfig(
                        system_instruction=types.Content(
                            parts=[types.Part(text=system_message)]
                        ),
                        ttl='3600s',
                        display_name='taxonomy-classification-cache'
                    )
                )
            )
            
            self._cached_content = cached_content
            print(f"[Cache] ✓ Cache created: {cached_content.name}")
            return cached_content
            
        except Exception as e:
            print(f"[Cache] ✗ Failed: {e}")
            return None
    
    async def query_async(
        self, 
        tweet_conversation: str, 
        max_retries: int = 2,
        use_cache: bool = False
    ) -> Optional[str]:
        """Query Gemini model asynchronously with optional caching."""
        cached_content = None
        if use_cache:
            cached_content = await self.create_cache()
        
        for attempt in range(max_retries):
            try:
                prompt_version = self.config['parameters']['prompt_selection']
                user_prompt = self.config[prompt_version].format(
                    tweet_conversation=tweet_conversation
                )
                
                safety_settings = [
                    types.SafetySetting(
                        category="HARM_CATEGORY_DANGEROUS_CONTENT",
                        threshold="BLOCK_NONE",
                    ),
                ]
                
                gen_config = types.GenerateContentConfig(
                    temperature=self.config['parameters']['temperature'],
                    safety_settings=safety_settings
                )
                
                if cached_content:
                    gen_config.cached_content = cached_content.name
                    full_prompt = user_prompt
                else:
                    full_prompt = self._build_prompt(tweet_conversation)
                
                loop = asyncio.get_event_loop()
                response = await loop.run_in_executor(
                    None,
                    lambda: self.client.models.generate_content(
                        model=self.config['parameters']['model'],
                        contents=full_prompt,
                        config=gen_config
                    )
                )
                
                if response and response.text:
                    cache_status = "cached" if cached_content else "no-cache"
                    print(f"[Gemini] ({cache_status}) Response: {len(response.text)} chars")
                    return response.text
                else:
                    if attempt < max_retries - 1:
                        await asyncio.sleep(2)
                    continue
                 
            except Exception as e:
                print(f"[Gemini] Error on attempt {attempt + 1}: {e}")
                if attempt < max_retries - 1:
                    await asyncio.sleep(10)
                continue
        
        print(f"[Gemini] Failed after {max_retries} attempts")
        return None
