"""
Application Configuration
"""

import os
import logging
from dataclasses import dataclass
from pathlib import Path


@dataclass
class AppConfig:
    """Main application configuration"""
    
    # API Settings
    model_name: str = "llama-3.3-70b-versatile"
    max_tokens_review: int = 2500
    max_tokens_chat: int = 1000
    temperature_review: float = 0.3
    temperature_chat: float = 0.7
    
    # Web Settings
    max_search_results: int = 5
    max_scrape_results: int = 3
    request_timeout: int = 10
    request_delay: float = 0.5
    max_content_length: int = 5000
    
    # Cache Settings
    cache_ttl_hours: int = 24
    cache_max_size: int = 100
    
    # Paths
    cache_dir: Path = Path(".cache")
    
    def __post_init__(self):
        """Setup after initialization"""
        self.cache_dir.mkdir(parents=True, exist_ok=True)


class Constants:
    """Application constants"""
    APP_NAME = "AI Product Review Assistant"
    APP_VERSION = "1.0.0"
    
    USER_AGENT = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"
    ACCEPT_HEADER = "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8"
    ACCEPT_LANGUAGE = "en-US,en;q=0.5"
    
    DEFAULT_CACHE_DIR = Path(".cache")