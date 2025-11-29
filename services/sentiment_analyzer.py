"""
Sentiment Analyzer Service
"""

import logging
from typing import List, Optional, Dict
from textblob import TextBlob
from vaderSentiment.vaderSentiment import SentimentIntensityAnalyzer

from models.review import ProductReview, SentimentScore
from models.sentiment import SentimentLexicon, SentimentCategory
from config import AppConfig
from utils.cache import CacheManager

logger = logging.getLogger(__name__)


class SentimentAnalyzerService:
    """Service for sentiment analysis with caching"""
    
    def __init__(self, cache_manager: Optional[CacheManager] = None, 
                 config: Optional[AppConfig] = None):
        self.cache = cache_manager
        self.config = config or AppConfig()
        self.lexicon = SentimentLexicon()
        self.vader = SentimentIntensityAnalyzer()
        self._enhance_vader_lexicon()
        
        logger.info("SentimentAnalyzerService initialized")
    
    def _enhance_vader_lexicon(self):
        """Enhance VADER with product-specific terms"""
        try:
            for term in self.lexicon.POSITIVE_TERMS:
                if term not in self.vader.lexicon:
                    self.vader.lexicon[term] = 2.0
            
            for term in self.lexicon.NEGATIVE_TERMS:
                if term not in self.vader.lexicon:
                    self.vader.lexicon[term] = -2.0
        except Exception as e:
            logger.warning(f"Failed to enhance VADER lexicon: {e}")
    
    def analyze_review(self, review: ProductReview) -> SentimentScore:
        """Analyze sentiment of a product review"""
        # Check cache
        if self.cache:
            cache_key = self._get_cache_key(review.product_name)
            cached_sentiment = self.cache.get(cache_key)
            if cached_sentiment:
                return SentimentScore(**cached_sentiment)
        
        logger.info(f"Analyzing sentiment for: {review.product_name}")
        
        # Build full text
        full_text = self._build_full_text(review)
        
        # TextBlob analysis
        blob = TextBlob(full_text)
        polarity = blob.sentiment.polarity
        subjectivity = blob.sentiment.subjectivity
        
        # VADER analysis
        vader_scores = self.vader.polarity_scores(full_text)
        compound = vader_scores['compound']
        
        # Categorize
        overall_sentiment = self._categorize_sentiment(compound)
        
        # Calculate confidence
        confidence = self._calculate_confidence(polarity, compound, subjectivity)
        
        # Emotional tone
        emotional_tone = self._determine_emotional_tone(full_text, compound)
        
        # Extract aspects
        positive_aspects = self._extract_aspects(review.pros, full_text, positive=True)
        negative_aspects = self._extract_aspects(review.cons, full_text, positive=False)
        
        sentiment_score = SentimentScore(
            overall_sentiment=overall_sentiment.value,
            polarity_score=polarity,
            subjectivity_score=subjectivity,
            compound_score=compound,
            positive_ratio=vader_scores['pos'],
            negative_ratio=vader_scores['neg'],
            neutral_ratio=vader_scores['neu'],
            sentiment_confidence=confidence,
            emotional_tone=emotional_tone,
            key_positive_aspects=positive_aspects,
            key_negative_aspects=negative_aspects
        )
        
        # Cache result
        if self.cache:
            self.cache.set(cache_key, sentiment_score.dict())
        
        logger.info(f"Sentiment: {overall_sentiment.value} ({compound:+.2f})")
        return sentiment_score
    
    def analyze_text_components(self, review: ProductReview) -> Dict[str, float]:
        """Analyze sentiment of individual components"""
        return {
            'pros_sentiment': self._analyze_text(" ".join(review.pros)),
            'cons_sentiment': self._analyze_text(" ".join(review.cons)),
            'verdict_sentiment': self._analyze_text(review.verdict),
            'specs_sentiment': self._analyze_text(review.specifications_inferred)
        }
    
    def _build_full_text(self, review: ProductReview) -> str:
        parts = [
            review.specifications_inferred,
            " ".join(review.pros),
            " ".join(review.cons),
            review.verdict
        ]
        return " ".join(parts)
    
    def _analyze_text(self, text: str) -> float:
        if not text or not text.strip():
            return 0.0
        try:
            scores = self.vader.polarity_scores(text)
            return scores['compound']
        except:
            return 0.0
    
    def _categorize_sentiment(self, compound_score: float) -> SentimentCategory:
        if compound_score >= 0.05:
            return SentimentCategory.POSITIVE
        elif compound_score <= -0.05:
            return SentimentCategory.NEGATIVE
        else:
            return SentimentCategory.MIXED
    
    def _calculate_confidence(self, polarity: float, compound: float, 
                             subjectivity: float) -> float:
        agreement = 1.0 - abs(polarity - compound) / 2.0
        magnitude = (abs(polarity) + abs(compound)) / 2.0
        objectivity_factor = 1.0 - (subjectivity * 0.3)
        confidence = (agreement * 0.4 + magnitude * 0.4 + objectivity_factor * 0.2)
        return round(min(max(confidence, 0.0), 1.0), 3)
    
    def _determine_emotional_tone(self, text: str, compound: float) -> str:
        if compound >= 0.5:
            return "Enthusiastic"
        elif compound >= 0.1:
            return "Satisfied"
        elif compound >= -0.1:
            return "Neutral"
        elif compound >= -0.5:
            return "Disappointed"
        else:
            return "Frustrated"
    
    def _extract_aspects(self, items: List[str], full_text: str, 
                        positive: bool = True) -> List[str]:
        text_lower = full_text.lower()
        aspects_found = set()
        
        for aspect, keywords in self.lexicon.ASPECT_KEYWORDS.items():
            for keyword in keywords:
                if keyword in text_lower:
                    for item in items:
                        if keyword in item.lower():
                            aspects_found.add(aspect.title())
                            break
        
        return sorted(list(aspects_found))[:5]
    
    def _get_cache_key(self, product_name: str) -> str:
        import hashlib
        return hashlib.md5(f"sentiment_{product_name}".encode()).hexdigest()