"""Configuration management for taxonomy classification."""

import yaml
from typing import Dict, Any
from pathlib import Path


class ConfigLoader:
    """Handles loading and caching of configuration files."""
    
    _cache: Dict[str, Dict] = {}
    
    @classmethod
    def load(cls, config_path: str = "prompt.yaml") -> Dict[str, Any]:
        """Load and cache config to avoid repeated file I/O."""
        if config_path not in cls._cache:
            with open(config_path, 'r') as file:
                cls._cache[config_path] = yaml.safe_load(file)
        return cls._cache[config_path]
    
    @classmethod
    def clear_cache(cls, config_path: str = None):
        """Clear cache for specific config or all configs."""
        if config_path:
            cls._cache.pop(config_path, None)
        else:
            cls._cache.clear()