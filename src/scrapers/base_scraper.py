from abc import ABC, abstractmethod
from typing import List
import json
import logging
from pathlib import Path
from src.models import ScrapedItem
from src.keyword_matcher import KeywordMatcher
from config.settings import SCRAPER_CONFIG_FILE

class BaseScraper(ABC):
    """Abstract base class for all scrapers"""
    
    def __init__(self, name: str):
        self.name = name
        self.config = self._load_config()
        self.keyword_matcher = KeywordMatcher()
        self.logger = logging.getLogger(f"scraper.{name}")
        self.results: List[ScrapedItem] = []
    
    def _load_config(self) -> dict:
        """Load scraper-specific configuration"""
        try:
            with open(SCRAPER_CONFIG_FILE, 'r', encoding='utf-8') as f:
                all_configs = json.load(f)
                return all_configs.get(self.name, {})
        except FileNotFoundError:
            self.logger.warning(f"Config file not found: {SCRAPER_CONFIG_FILE}")
            return {}
    
    def is_enabled(self) -> bool:
        """Check if this scraper is enabled in config"""
        return self.config.get('enabled', False)
    
    @abstractmethod
    def scrape(self) -> List[ScrapedItem]:
        """
        Main scraping method - must be implemented by subclasses
        
        Returns:
            List of ScrapedItem objects
        """
        pass
    
    def filter_by_keywords(self, items: List[ScrapedItem]) -> List[ScrapedItem]:
        """
        Filter items based on keyword relevance
        
        Args:
            items: List of ScrapedItem objects
        
        Returns:
            Filtered list of relevant items
        """
        filtered = []
        
        for item in items:
            # Combine title, description, and content for analysis
            text_to_analyze = " ".join(filter(None, [
                item.title,
                item.description,
                item.content
            ]))
            
            # Analyze text
            analysis = self.keyword_matcher.analyze_text(text_to_analyze)
            
            if analysis['is_relevant']:
                # Update item with keyword data
                item.keywords_matched = analysis['matched_keywords']
                item.categories = analysis['categories']
                filtered.append(item)
        
        self.logger.info(
            f"Filtered {len(items)} items to {len(filtered)} relevant items"
        )
        
        return filtered
    
    def log_progress(self, message: str):
        """Log progress message"""
        self.logger.info(f"[{self.name}] {message}")
    
    def log_error(self, message: str, exception: Exception = None):
        """Log error message"""
        if exception:
            self.logger.error(f"[{self.name}] {message}: {str(exception)}")
        else:
            self.logger.error(f"[{self.name}] {message}")
