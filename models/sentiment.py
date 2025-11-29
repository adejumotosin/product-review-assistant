"""
Sentiment Data Models and Lexicon
"""

from typing import Set, Dict, List
from enum import Enum


class SentimentCategory(str, Enum):
    """Sentiment categories"""
    POSITIVE = "Positive"
    NEGATIVE = "Negative"
    MIXED = "Mixed"
    NEUTRAL = "Neutral"


class SentimentLexicon:
    """Product-specific sentiment lexicon"""
    
    POSITIVE_TERMS: Set[str] = {
        'excellent', 'outstanding', 'superb', 'exceptional', 'premium',
        'superior', 'top-notch', 'high-quality', 'well-built', 'durable',
        'fast', 'powerful', 'efficient', 'smooth', 'responsive',
        'reliable', 'consistent', 'stable', 'accurate',
        'amazing', 'fantastic', 'wonderful', 'impressive', 'stunning',
        'beautiful', 'elegant', 'sleek', 'comfortable', 'intuitive',
        'worth', 'valuable', 'affordable', 'reasonable', 'justified',
        'recommend', 'love', 'perfect', 'ideal', 'flawless',
        'brilliant', 'incredible', 'awesome', 'great', 'good'
    }
    
    NEGATIVE_TERMS: Set[str] = {
        'poor', 'cheap', 'flimsy', 'fragile', 'defective',
        'broken', 'damaged', 'faulty', 'inferior', 'subpar',
        'slow', 'sluggish', 'laggy', 'unresponsive', 'unreliable',
        'inconsistent', 'unstable', 'buggy', 'glitchy',
        'disappointing', 'terrible', 'awful', 'horrible', 'frustrating',
        'annoying', 'difficult', 'complicated', 'confusing', 'uncomfortable',
        'overpriced', 'expensive', 'waste', 'rip-off', 'not-worth',
        'avoid', 'regret', 'hate', 'worst', 'bad', 'useless'
    }
    
    INTENSIFIERS: Set[str] = {
        'very', 'extremely', 'incredibly', 'absolutely', 'totally',
        'completely', 'highly', 'exceptionally', 'remarkably', 'particularly'
    }
    
    DIMINISHERS: Set[str] = {
        'somewhat', 'slightly', 'fairly', 'rather', 'quite',
        'relatively', 'moderately', 'reasonably', 'barely', 'hardly'
    }
    
    NEGATIONS: Set[str] = {
        'not', 'no', 'never', 'none', 'nobody', 'nothing',
        'neither', 'nowhere', 'hardly', "don't", "doesn't",
        "didn't", "won't", "wouldn't", "shouldn't", "can't", "cannot"
    }
    
    ASPECT_KEYWORDS: Dict[str, List[str]] = {
        'quality': ['quality', 'build', 'durability', 'material', 'construction'],
        'performance': ['performance', 'speed', 'fast', 'slow', 'responsive'],
        'value': ['price', 'value', 'worth', 'expensive', 'cheap', 'cost'],
        'design': ['design', 'look', 'aesthetic', 'style', 'appearance'],
        'features': ['features', 'functionality', 'capability', 'options'],
        'usability': ['easy', 'difficult', 'intuitive', 'complicated', 'user-friendly']
    }
    
    EMOTIONAL_TONES: Dict[str, List[str]] = {
        'enthusiastic': ['love', 'amazing', 'awesome', 'fantastic', 'incredible'],
        'satisfied': ['good', 'satisfied', 'happy', 'pleased', 'content'],
        'disappointed': ['disappointing', 'expected', 'unfortunately', 'hoped'],
        'frustrated': ['frustrating', 'annoying', 'irritating', 'infuriating']
    }