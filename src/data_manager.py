import json
from pathlib import Path
from datetime import datetime
from typing import List, Dict
from src.models import ScrapedItem, ScrapeMetadata
from config.settings import DATA_DIR, DEDUPLICATE_RESULTS

class DataManager:
    """Manage storage and retrieval of scraped data"""
    
    def __init__(self):
        self.data_dir = Path(DATA_DIR)
        self.data_dir.mkdir(exist_ok=True)
        self.today_dir = self._get_today_directory()
        self.seen_hashes = set()
        
        # Initialize database manager if enabled
        from config.settings import USE_DATABASE
        if USE_DATABASE:
            from src.database import DatabaseManager
            self.db = DatabaseManager()
        else:
            self.db = None
    
    def _get_today_directory(self) -> Path:
        """Create and return today's data directory"""
        today = datetime.now().strftime("%Y-%m-%d")
        today_dir = self.data_dir / today
        today_dir.mkdir(exist_ok=True)
        return today_dir
    
    def save_to_json(
        self,
        items: List[ScrapedItem],
        source_name: str,
        metadata: ScrapeMetadata = None
    ) -> Path:
        """
        Save scraped items to JSON file
        
        Args:
            items: List of ScrapedItem objects
            source_name: Name of the source (e.g., 'reddit', 'arxiv')
            metadata: Optional metadata about the scrape
        
        Returns:
            Path to saved JSON file
        """
        # Deduplicate if enabled
        if DEDUPLICATE_RESULTS:
            items = self._deduplicate(items)
        
        # Prepare data structure
        data = {
            "scrape_metadata": metadata.to_dict() if metadata else {
                "date": datetime.now().strftime("%Y-%m-%d"),
                "source": source_name,
                "total_items": len(items),
                "execution_time_seconds": 0
            },
            "items": [item.to_dict() for item in items]
        }
        
        # Save to file
        output_file = self.today_dir / f"{source_name}.json"
        with open(output_file, 'w', encoding='utf-8') as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
        
        # Also save to database if enabled
        if self.db is not None:
            result = self.db.insert_articles_batch(items)
            if metadata:
                self.db.record_scrape_session(metadata)
            print(f"Database: {result['inserted']} inserted, {result['duplicates']} duplicates")
        
        return output_file
    
    def _deduplicate(self, items: List[ScrapedItem]) -> List[ScrapedItem]:
        """
        Remove duplicate items based on hash
        
        Args:
            items: List of ScrapedItem objects
        
        Returns:
            Deduplicated list
        """
        unique_items = []
        
        for item in items:
            item_hash = item.generate_hash()
            if item_hash not in self.seen_hashes:
                self.seen_hashes.add(item_hash)
                unique_items.append(item)
        
        return unique_items
    
    def load_existing(self, source_name: str) -> List[Dict]:
        """
        Load existing data for a source from today's directory
        
        Args:
            source_name: Name of the source
        
        Returns:
            List of items or empty list if file doesn't exist
        """
        file_path = self.today_dir / f"{source_name}.json"
        
        if not file_path.exists():
            return []
        
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                data = json.load(f)
                return data.get('items', [])
        except Exception as e:
            print(f"Error loading {file_path}: {e}")
            return []
    
    def create_summary(self, all_items: List[ScrapedItem]) -> Path:
        """
        Create a combined summary of all scraped items
        
        Args:
            all_items: List of all ScrapedItem objects from all sources
        
        Returns:
            Path to summary JSON file
        """
        # Group by source
        by_source = {}
        for item in all_items:
            source = item.source
            if source not in by_source:
                by_source[source] = []
            by_source[source].append(item.to_dict())
        
        # Create summary structure
        summary = {
            "generated_at": datetime.now().strftime("%Y-%m-%dT%H:%M:%S"),
            "total_items": len(all_items),
            "sources": {
                source: len(items) for source, items in by_source.items()
            },
            "items_by_source": by_source,
            "all_items": [item.to_dict() for item in all_items]
        }
        
        # Save summary
        summary_file = self.today_dir / "all_results.json"
        with open(summary_file, 'w', encoding='utf-8') as f:
            json.dump(summary, f, ensure_ascii=False, indent=2)
        
        return summary_file
    
    def get_statistics(self, items: List[ScrapedItem]) -> Dict:
        """
        Generate statistics about scraped items
        
        Args:
            items: List of ScrapedItem objects
        
        Returns:
            Dictionary of statistics
        """
        if not items:
            return {
                "total_items": 0,
                "by_source": {},
                "by_category": {},
                "avg_relevance_score": 0
            }
        
        # Count by source
        by_source = {}
        by_category = {}
        total_score = 0
        
        for item in items:
            # By source
            source = item.source
            by_source[source] = by_source.get(source, 0) + 1
            
            # By category
            for category in item.categories:
                by_category[category] = by_category.get(category, 0) + 1
            
            # Relevance score
            total_score += item.relevance_score
        
        return {
            "total_items": len(items),
            "by_source": by_source,
            "by_category": by_category,
            "avg_relevance_score": round(total_score / len(items), 2) if items else 0
        }
