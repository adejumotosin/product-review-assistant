"""
AI Review Generator
"""

import logging
import json
import time
from typing import List
from datetime import datetime

from groq import Groq
from pydantic import ValidationError as PydanticValidationError

from models.review import ProductReview, EnhancedProductReview, SearchResult, ScrapedContent
from config import AppConfig
from utils.exceptions import AIGenerationError, ValidationError

logger = logging.getLogger(__name__)


class ReviewGenerator:
    """AI review generator"""
    
    def __init__(self, groq_client: Groq, config: AppConfig):
        self.client = groq_client
        self.config = config
    
    def generate_web_review(self, product_name: str, 
                           search_results: List[SearchResult],
                           scraped_content: List[ScrapedContent]) -> ProductReview:
        """Generate review from web data"""
        context = self._build_context(product_name, search_results, scraped_content)
        
        system_prompt = """You are an expert product reviewer. Create a comprehensive review based STRICTLY on provided sources.

Rules:
1. Use ONLY information from provided sources
2. Be specific - reference actual features/specs found
3. Include pricing if mentioned
4. Be balanced - mention both strengths and weaknesses
5. NEVER fabricate information

Output must be valid JSON."""

        user_prompt = f"""Based on this web information, create a product review:

{context}

Generate JSON with this structure:
{{
  "product_name": "Full product name",
  "specifications_inferred": "Key specs summary",
  "predicted_rating": "X.X / 5.0",
  "pros": ["Pro 1", "Pro 2", "Pro 3"],
  "cons": ["Con 1", "Con 2", "Con 3"],
  "verdict": "Detailed conclusion",
  "price_info": "Current pricing or 'Price varies'",
  "sources": {json.dumps([c.url for c in scraped_content])},
  "last_updated": "{datetime.now().strftime('%Y-%m-%d')}",
  "data_source_type": "free_web_search"
}}"""

        try:
            response = self.client.chat.completions.create(
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": user_prompt}
                ],
                model=self.config.model_name,
                response_format={"type": "json_object"},
                temperature=self.config.temperature_review,
                max_tokens=self.config.max_tokens_review
            )
            
            review_data = json.loads(response.choices[0].message.content)
            
            # Ensure required fields
            if not review_data.get('sources'):
                review_data['sources'] = [c.url for c in scraped_content]
            
            return ProductReview(**review_data)
            
        except Exception as e:
            logger.error(f"Review generation failed: {e}")
            raise AIGenerationError(f"Failed to generate review: {str(e)}")
    
    def generate_ai_knowledge_review(self, product_name: str) -> ProductReview:
        """Generate review from AI knowledge"""
        return ProductReview.from_ai_knowledge(product_name)
    
    def _build_context(self, product_name: str, 
                      search_results: List[SearchResult],
                      scraped_content: List[ScrapedContent]) -> str:
        """Build context from web data"""
        parts = [f"# Product: {product_name}\n"]
        
        parts.append("## Search Results:\n")
        for i, result in enumerate(search_results, 1):
            parts.append(f"{i}. {result.title}")
            parts.append(f"   {result.snippet}\n")
        
        if scraped_content:
            parts.append("\n## Detailed Content:\n")
            for i, content in enumerate(scraped_content, 1):
                parts.append(f"### Source {i}: {content.title}")
                parts.append(f"{content.content[:2000]}...\n")
        
        return "\n".join(parts)


class EnhancedReviewGenerator(ReviewGenerator):
    """Enhanced generator with sentiment and images"""
    
    def __init__(self, groq_client: Groq, config: AppConfig,
                 sentiment_analyzer, image_fetcher=None):
        super().__init__(groq_client, config)
        self.sentiment_analyzer = sentiment_analyzer
        self.image_fetcher = image_fetcher
    
    def generate_enhanced_review(self, product_name: str,
                                search_results: List[SearchResult],
                                scraped_content: List[ScrapedContent]) -> EnhancedProductReview:
        """Generate enhanced review with sentiment and images"""
        # Generate base review
        base_review = self.generate_web_review(product_name, search_results, scraped_content)
        
        # Analyze sentiment
        logger.debug("Analyzing sentiment...")
        sentiment = self.sentiment_analyzer.analyze_review(base_review)
        component_sentiments = self.sentiment_analyzer.analyze_text_components(base_review)
        
        # Fetch images (if available)
        product_images = []
        primary_image_url = None
        
        if self.image_fetcher:
            try:
                logger.debug("Fetching images...")
                product_images = self.image_fetcher.fetch_product_images(product_name, max_images=5)
                if product_images:
                    primary_image_url = product_images[0].url
            except Exception as e:
                logger.warning(f"Image fetch failed: {e}")
        
        # Create enhanced review
        return EnhancedProductReview(
            **base_review.dict(),
            sentiment_analysis=sentiment,
            product_images=product_images,
            primary_image_url=primary_image_url,
            pros_sentiment=component_sentiments.get('pros_sentiment'),
            cons_sentiment=component_sentiments.get('cons_sentiment'),
            verdict_sentiment=component_sentiments.get('verdict_sentiment')
        )
    
    def generate_enhanced_ai_review(self, product_name: str) -> EnhancedProductReview:
        """Generate enhanced AI knowledge review"""
        base_review = self.generate_ai_knowledge_review(product_name)
        
        # Add sentiment
        sentiment = self.sentiment_analyzer.analyze_review(base_review)
        component_sentiments = self.sentiment_analyzer.analyze_text_components(base_review)
        
        return EnhancedProductReview(
            **base_review.dict(),
            sentiment_analysis=sentiment,
            product_images=[],
            primary_image_url=None,
            pros_sentiment=component_sentiments.get('pros_sentiment'),
            cons_sentiment=component_sentiments.get('cons_sentiment'),
            verdict_sentiment=component_sentiments.get('verdict_sentiment')
        )