"""
Product Review Data Models
"""

from pydantic import BaseModel, Field, validator
from typing import List, Optional, Dict
from datetime import datetime
from enum import Enum


class DataSourceType(str, Enum):
    """Types of data sources"""
    WEB_SEARCH = "free_web_search"
    AI_KNOWLEDGE = "ai_knowledge"


class SearchResult(BaseModel):
    """Search result model"""
    title: str
    url: str
    snippet: str
    domain: str = ""
    relevance_score: Optional[float] = None


class ScrapedContent(BaseModel):
    """Scraped content model"""
    url: str
    title: str
    content: str
    content_length: int
    scrape_timestamp: datetime
    success: bool = True
    error_message: Optional[str] = None


class ProductImage(BaseModel):
    """Product image model"""
    url: str
    thumbnail_url: Optional[str] = None
    source: str
    width: Optional[int] = None
    height: Optional[int] = None
    alt_text: Optional[str] = None


class SentimentScore(BaseModel):
    """Sentiment analysis scores"""
    overall_sentiment: str
    polarity_score: float
    subjectivity_score: float
    compound_score: float
    positive_ratio: float
    negative_ratio: float
    neutral_ratio: float
    sentiment_confidence: float
    emotional_tone: str
    key_positive_aspects: List[str] = []
    key_negative_aspects: List[str] = []
    
    @property
    def sentiment_emoji(self) -> str:
        if self.compound_score >= 0.5:
            return "😊"
        elif self.compound_score >= 0.1:
            return "🙂"
        elif self.compound_score >= -0.1:
            return "😐"
        elif self.compound_score >= -0.5:
            return "😕"
        else:
            return "😞"
    
    @property
    def sentiment_color(self) -> str:
        if self.compound_score >= 0.5:
            return "#4CAF50"
        elif self.compound_score >= 0.1:
            return "#8BC34A"
        elif self.compound_score >= -0.1:
            return "#FFC107"
        elif self.compound_score >= -0.5:
            return "#FF9800"
        else:
            return "#F44336"
    
    @property
    def confidence_level(self) -> str:
        if self.sentiment_confidence >= 0.7:
            return "High"
        elif self.sentiment_confidence >= 0.4:
            return "Medium"
        else:
            return "Low"


class ProductReview(BaseModel):
    """Product review model"""
    product_name: str
    specifications_inferred: str
    predicted_rating: str
    pros: List[str]
    cons: List[str]
    verdict: str
    price_info: str = "Price not available"
    sources: List[str] = []
    last_updated: str = ""
    data_source_type: str = "free_web_search"
    
    @classmethod
    def from_ai_knowledge(cls, product_name: str) -> 'ProductReview':
        return cls(
            product_name=product_name,
            specifications_inferred="Based on AI training data (updated January 2025)",
            predicted_rating="N/A (AI Knowledge)",
            pros=["Information from AI training data"],
            cons=["May not reflect current specifications or pricing"],
            verdict="This review is based on AI training data. Please verify with official sources.",
            price_info="Price varies - check current retailers",
            sources=["AI Training Data (Updated January 2025)"],
            last_updated=datetime.now().strftime('%Y-%m-%d'),
            data_source_type="ai_knowledge"
        )


class EnhancedProductReview(ProductReview):
    """Enhanced review with sentiment and images"""
    sentiment_analysis: Optional[SentimentScore] = None
    product_images: List[ProductImage] = []
    primary_image_url: Optional[str] = None
    pros_sentiment: Optional[float] = None
    cons_sentiment: Optional[float] = None
    verdict_sentiment: Optional[float] = None