"""
Custom Exception Classes
"""


class ProductReviewError(Exception):
    """Base exception for product review errors"""
    pass


class SearchError(ProductReviewError):
    """Search-related errors"""
    pass


class ScrapingError(ProductReviewError):
    """Web scraping errors"""
    pass


class AIGenerationError(ProductReviewError):
    """AI generation errors"""
    pass


class ValidationError(ProductReviewError):
    """Data validation errors"""
    pass


class CacheError(ProductReviewError):
    """Cache-related errors"""
    pass