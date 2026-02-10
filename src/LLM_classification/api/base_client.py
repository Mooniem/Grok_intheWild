"""Base client interface for AI model APIs."""

from abc import ABC, abstractmethod
from typing import Dict, Optional


class BaseModelClient(ABC):
    """Abstract base class for AI model clients."""
    
    def __init__(self, api_key: str, config: Dict):
        self.api_key = api_key
        self.config = config
    
    @abstractmethod
    async def query_async(
        self, 
        prompt: str, 
        max_retries: int = 2
    ) -> Optional[str]:
        """Query the model asynchronously."""
        pass
    
    def _build_prompt(self, tweet_conversation: str) -> str:
        """Build full prompt from system message and user content."""
        prompt_version = self.config['parameters']['prompt_selection']
        user_prompt = self.config[prompt_version].format(
            tweet_conversation=tweet_conversation
        )
        return f"{self.config['system_message']}\n\n{user_prompt}"
