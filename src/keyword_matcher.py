import json
import re
from typing import List, Set
from pathlib import Path
from config.settings import KEYWORDS_FILE, MIN_RELEVANCE_SCORE

class KeywordMatcher:
    """Intelligent keyword matching and categorization engine"""
    
    def __init__(self):
        self.keywords = self._load_keywords()
        self.all_keywords = self._flatten_keywords()
    
    def _load_keywords(self) -> dict:
        """Load keywords from JSON configuration file"""
        try:
            with open(KEYWORDS_FILE, 'r', encoding='utf-8') as f:
                return json.load(f)
        except FileNotFoundError:
            print(f"Warning: Keywords file not found at {KEYWORDS_FILE}")
            return {}
    
    def _flatten_keywords(self) -> Set[str]:
        """Create a flat set of all keywords for quick lookup"""
        all_kw = set()
        for category_data in self.keywords.values():
            if isinstance(category_data, dict):
                for lang_keywords in category_data.values():
                    all_kw.update([kw.lower() for kw in lang_keywords])
            elif isinstance(category_data, list):
                all_kw.update([kw.lower() for kw in category_data])
        return all_kw
    
    def match_keywords(self, text: str) -> List[str]:
        """
        Find all matching keywords in text
        
        Args:
            text: Text to search for keywords
        
        Returns:
            List of matched keywords
        """
        if not text:
            return []
        
        text_lower = text.lower()
        matched = []
        
        for keyword in self.all_keywords:
            # Use word boundaries to avoid partial matches
            # But also check for exact substring match for phrases
            pattern = r'\b' + re.escape(keyword) + r'\b'
            if re.search(pattern, text_lower):
                matched.append(keyword)
        
        return list(set(matched))  # Remove duplicates
    
    def calculate_relevance_score(self, matched_keywords: List[str]) -> int:
        """
        Calculate relevance score based on number of matched keywords
        
        Args:
            matched_keywords: List of matched keywords
        
        Returns:
            Relevance score (integer)
        """
        return len(matched_keywords)
    
    def categorize(self, matched_keywords: List[str]) -> List[str]:
        """
        Determine categories based on matched keywords
        
        Args:
            matched_keywords: List of matched keywords
        
        Returns:
            List of category names
        """
        categories = set()
        
        for keyword in matched_keywords:
            keyword_lower = keyword.lower()
            
            # Check which category this keyword belongs to
            for category_name, category_data in self.keywords.items():
                if isinstance(category_data, dict):
                    # Multi-language keywords
                    for lang_keywords in category_data.values():
                        if keyword_lower in [kw.lower() for kw in lang_keywords]:
                            categories.add(category_name)
                elif isinstance(category_data, list):
                    # Single-language keywords
                    if keyword_lower in [kw.lower() for kw in category_data]:
                        categories.add(category_name)
        
        return list(categories)
    
    def is_relevant(self, text: str, min_score: int = MIN_RELEVANCE_SCORE) -> bool:
        """
        Check if text is relevant based on keyword matching
        
        Args:
            text: Text to check
            min_score: Minimum relevance score required
        
        Returns:
            True if text is relevant, False otherwise
        """
        matched = self.match_keywords(text)
        score = self.calculate_relevance_score(matched)
        return score >= min_score
    
    def analyze_text(self, text: str) -> dict:
        """
        Comprehensive text analysis
        
        Args:
            text: Text to analyze
        
        Returns:
            Dictionary with matched keywords, score, categories, and relevance flag
        """
        matched_keywords = self.match_keywords(text)
        score = self.calculate_relevance_score(matched_keywords)
        categories = self.categorize(matched_keywords)
        is_relevant = score >= MIN_RELEVANCE_SCORE
        
        return {
            "matched_keywords": matched_keywords,
            "relevance_score": score,
            "categories": categories,
            "is_relevant": is_relevant
        }
