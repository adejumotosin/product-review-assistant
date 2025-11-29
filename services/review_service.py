"""
Review Service - Full Version with Web Search
"""

import logging
from typing import Optional

from groq import Groq

from models.review import ProductReview, EnhancedProductReview
from services.search_client import AdvancedSearchClient
from services.scraper import ContentScraper
from services.review_generator import ReviewGenerator, EnhancedReviewGenerator
from services.sentiment_analyzer import SentimentAnalyzerService
from config import AppConfig
from utils.cache import CacheManager
from utils.exceptions import ProductReviewError, SearchError

logger = logging.getLogger(__name__)


class ProductReviewService:
    """Main service for product review generation"""
    
    def __init__(self, groq_api_key: str, config: Optional[AppConfig] = None):
        self.config = config or AppConfig()
        self.groq_client = Groq(api_key=groq_api_key)
        self.cache_manager = CacheManager(
            cache_dir=self.config.cache_dir,
            ttl_hours=self.config.cache_ttl_hours,
            max_size=self.config.cache_max_size
        )
        
        # Initialize components
        self.search_client = AdvancedSearchClient(self.cache_manager, self.config)
        self.scraper = ContentScraper(self.cache_manager, self.config)
        self.review_generator = ReviewGenerator(self.groq_client, self.config)
        
        logger.info("ProductReviewService initialized")
    
    def generate_review(self, product_name: str, 
                       use_web_search: bool = True) -> ProductReview:
        """Generate product review"""
        try:
            if use_web_search:
                return self._generate_web_review(product_name)
            else:
                return self._generate_ai_knowledge_review(product_name)
        except ProductReviewError:
            raise
        except Exception as e:
            logger.error(f"Unexpected error: {e}")
            raise ProductReviewError(f"Failed to generate review: {str(e)}")
    
    def _generate_web_review(self, product_name: str) -> ProductReview:
        """Generate review using web search"""
        logger.info(f"Searching for: {product_name}")
        search_results = self.search_client.search(product_name)
        
        if not search_results:
            raise SearchError("No search results found")
        
        logger.info(f"Scraping {len(search_results)} sources")
        scraped_content = self.scraper.scrape_content(search_results)
        
        logger.info("Generating AI review")
        return self.review_generator.generate_web_review(
            product_name, search_results, scraped_content
        )
    
    def _generate_ai_knowledge_review(self, product_name: str) -> ProductReview:
        """Generate review using AI knowledge"""
        return self.review_generator.generate_ai_knowledge_review(product_name)


class EnhancedProductReviewService(ProductReviewService):
    """Enhanced service with sentiment analysis"""
    
    def __init__(self, groq_api_key: str, config: Optional[AppConfig] = None):
        super().__init__(groq_api_key, config)
        
        # Initialize sentiment analyzer
        self.sentiment_analyzer = SentimentAnalyzerService(
            cache_manager=self.cache_manager,
            config=self.config
        )
        
        # Replace with enhanced generator
        self.review_generator = EnhancedReviewGenerator(
            self.groq_client,
            self.config,
            self.sentiment_analyzer,
            image_fetcher=None  # Images feature optional
        )
        
        logger.info("EnhancedProductReviewService initialized")
    
    def generate_review(self, product_name: str,
                       use_web_search: bool = True) -> EnhancedProductReview:
        """Generate enhanced review with sentiment"""
        try:
            if use_web_search:
                return self._generate_enhanced_web_review(product_name)
            else:
                return self._generate_enhanced_ai_review(product_name)
        except ProductReviewError:
            raise
        except Exception as e:
            logger.error(f"Unexpected error: {e}")
            raise ProductReviewError(f"Failed to generate review: {str(e)}")
    
    def _generate_enhanced_web_review(self, product_name: str) -> EnhancedProductReview:
        """Generate enhanced review using web search"""
        logger.info(f"Searching for: {product_name}")
        search_results = self.search_client.search(product_name)
        
        if not search_results:
            raise SearchError("No search results found")
        
        logger.info(f"Scraping {len(search_results)} sources")
        scraped_content = self.scraper.scrape_content(search_results)
        
        logger.info("Generating enhanced AI review")
        return self.review_generator.generate_enhanced_review(
            product_name, search_results, scraped_content
        )
    
    def _generate_enhanced_ai_review(self, product_name: str) -> EnhancedProductReview:
        """Generate enhanced AI knowledge review"""
        return self.review_generator.generate_enhanced_ai_review(product_name)