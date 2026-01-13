from dataclasses import dataclass, asdict, field
from datetime import datetime
from typing import List, Optional, Dict, Any
import hashlib

@dataclass
class ScrapedItem:
    """Standard data model for all scraped content"""
    title: str
    url: str
    source: str  # Website name (e.g., 'reddit', 'arxiv')
    description: Optional[str] = None
    content: Optional[str] = None
    posted_date: Optional[str] = None
    scraped_date: str = field(default_factory=lambda: datetime.now().strftime("%Y-%m-%dT%H:%M:%S"))
    keywords_matched: List[str] = field(default_factory=list)
    categories: List[str] = field(default_factory=list)
    metadata: Dict[str, Any] = field(default_factory=dict)
    
    def to_dict(self) -> dict:
        """Convert to dictionary for JSON serialization"""
        return asdict(self)
    
    def generate_hash(self) -> str:
        """Generate unique hash for deduplication based on URL and title"""
        hash_input = f"{self.url}{self.title}".lower().strip()
        return hashlib.md5(hash_input.encode()).hexdigest()
    
    @property
    def relevance_score(self) -> int:
        """Calculate relevance based on number of matched keywords"""
        return len(self.keywords_matched)
    
    def __repr__(self) -> str:
        return f"ScrapedItem(title='{self.title[:50]}...', source='{self.source}', score={self.relevance_score})"


@dataclass
class ScrapeMetadata:
    """Metadata about a scraping session"""
    date: str
    source: str
    total_items: int
    execution_time_seconds: float
    errors: List[str] = field(default_factory=list)
    
    def to_dict(self) -> dict:
        return asdict(self)
