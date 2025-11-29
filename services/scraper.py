"""
Content Scraper
"""

import logging
import time
import re
from typing import List, Optional
from datetime import datetime

import requests
from bs4 import BeautifulSoup

from models.review import SearchResult, ScrapedContent
from config import AppConfig, Constants
from utils.cache import CacheManager
from utils.exceptions import ScrapingError

logger = logging.getLogger(__name__)


class ContentScraper:
    """Web content scraper"""
    
    def __init__(self, cache_manager: CacheManager, config: AppConfig):
        self.cache = cache_manager
        self.config = config
        self.session = requests.Session()
        self.session.headers.update({'User-Agent': Constants.USER_AGENT})
    
    def scrape_content(self, search_results: List[SearchResult]) -> List[ScrapedContent]:
        """Scrape content from search results"""
        scraped_data = []
        
        for i, result in enumerate(search_results[:self.config.max_scrape_results]):
            try:
                content = self._scrape_single_page(result.url, result.title)
                if content:
                    scraped_data.append(content)
                    logger.info(f"Scraped {i+1}/{len(search_results)}: {result.url}")
                
                if i < len(search_results) - 1:
                    time.sleep(self.config.request_delay)
                    
            except Exception as e:
                logger.warning(f"Failed to scrape {result.url}: {e}")
                continue
        
        return scraped_data
    
    def _scrape_single_page(self, url: str, title: str) -> Optional[ScrapedContent]:
        """Scrape a single web page"""
        cache_key = self._generate_cache_key(url)
        cached_content = self.cache.get(cache_key)
        
        if cached_content:
            return ScrapedContent(**cached_content)
        
        try:
            response = self.session.get(url, timeout=self.config.request_timeout)
            response.raise_for_status()
            
            soup = BeautifulSoup(response.text, 'html.parser')
            
            # Remove unwanted elements
            for element in soup(['script', 'style', 'nav', 'footer', 'header', 'aside']):
                element.decompose()
            
            # Extract main content
            content = self._extract_main_content(soup)
            if not content:
                return None
            
            # Clean and truncate
            cleaned_content = self._clean_content(content)
            truncated_content = cleaned_content[:self.config.max_content_length]
            
            scraped_content = ScrapedContent(
                url=url,
                title=title,
                content=truncated_content,
                content_length=len(truncated_content),
                scrape_timestamp=datetime.now()
            )
            
            # Cache the content
            self.cache.set(cache_key, scraped_content.dict())
            
            return scraped_content
            
        except Exception as e:
            logger.warning(f"Scraping failed for {url}: {e}")
            return None
    
    def _extract_main_content(self, soup: BeautifulSoup) -> Optional[str]:
        """Extract main content from page"""
        content_selectors = [
            'main', 'article',
            'div.content', 'div#content',
            'div.main-content', 'div.article-content'
        ]
        
        for selector in content_selectors:
            element = soup.select_one(selector)
            if element:
                return element.get_text(separator=' ', strip=True)
        
        # Fallback to body
        body = soup.find('body')
        if body:
            return body.get_text(separator=' ', strip=True)
        
        return None
    
    def _clean_content(self, content: str) -> str:
        """Clean extracted content"""
        content = ' '.join(content.split())
        content = re.sub(r'\n\s*\n', '\n\n', content)
        return content
    
    def _generate_cache_key(self, url: str) -> str:
        import hashlib
        return hashlib.md5(f"content_{url}".encode()).hexdigest()