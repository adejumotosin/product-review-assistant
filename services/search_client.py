"""
Web Search Client
"""

import logging
import time
import hashlib
from typing import List, Optional
from urllib.parse import urlparse, quote_plus
from datetime import datetime

import requests
from bs4 import BeautifulSoup

from models.review import SearchResult
from config import AppConfig, Constants
from utils.cache import CacheManager
from utils.exceptions import SearchError

logger = logging.getLogger(__name__)


class WebSearchClient:
    """Web search client with caching"""
    
    def __init__(self, cache_manager: CacheManager, config: AppConfig):
        self.cache = cache_manager
        self.config = config
        self.session = self._create_session()
    
    def _create_session(self) -> requests.Session:
        session = requests.Session()
        session.headers.update({
            'User-Agent': Constants.USER_AGENT,
            'Accept': Constants.ACCEPT_HEADER,
            'Accept-Language': Constants.ACCEPT_LANGUAGE,
        })
        return session
    
    def search(self, product_name: str) -> List[SearchResult]:
        """Search for product information"""
        cache_key = self._generate_cache_key(product_name)
        cached_results = self.cache.get(cache_key)
        
        if cached_results:
            logger.info(f"Using cached search results for: {product_name}")
            return [SearchResult(**result) for result in cached_results]
        
        try:
            query = f"{product_name} specifications review price features"
            results = self._duckduckgo_search(query)
            
            if results:
                self.cache.set(cache_key, [result.dict() for result in results])
            
            return results
        except Exception as e:
            logger.error(f"Search failed: {e}")
            raise SearchError(f"Search failed: {str(e)}")
    
    def _duckduckgo_search(self, query: str) -> List[SearchResult]:
        """Perform DuckDuckGo search"""
        try:
            url = "https://html.duckduckgo.com/html/"
            data = {'q': query}
            
            response = self.session.post(url, data=data, timeout=self.config.request_timeout)
            response.raise_for_status()
            
            soup = BeautifulSoup(response.text, 'html.parser')
            results = []
            
            for result in soup.find_all('div', class_='result')[:self.config.max_search_results]:
                link = result.find('a', class_='result__a')
                snippet = result.find('a', class_='result__snippet')
                
                if link and snippet:
                    url = self._clean_url(link.get('href', ''))
                    domain = self._extract_domain(url)
                    
                    results.append(SearchResult(
                        title=link.text.strip(),
                        url=url,
                        snippet=snippet.text.strip(),
                        domain=domain
                    ))
            
            return results
        except Exception as e:
            raise SearchError(f"Search failed: {str(e)}")
    
    def _clean_url(self, url: str) -> str:
        if url.startswith('//'):
            return 'https:' + url
        return url
    
    def _extract_domain(self, url: str) -> str:
        try:
            parsed = urlparse(url)
            return parsed.netloc
        except:
            return ""
    
    def _generate_cache_key(self, product_name: str) -> str:
        key_string = f"search_{product_name}".lower()
        return hashlib.md5(key_string.encode()).hexdigest()


class AdvancedSearchClient(WebSearchClient):
    """Advanced search client (inherits from WebSearchClient)"""
    pass