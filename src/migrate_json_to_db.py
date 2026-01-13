"""
Migration script to import existing JSON data into SQLite database
Run this script to populate the database with historical data from JSON files
"""

import json
from pathlib import Path
from datetime import datetime
from typing import List, Dict
import sys

# Add project root to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from src.database import DatabaseManager
from src.models import ScrapedItem
from config.settings import DATA_DIR


class JSONMigrator:
    """Migrate JSON data to SQLite database"""
    
    def __init__(self, db_manager: DatabaseManager = None):
        self.db = db_manager or DatabaseManager()
        self.stats = {
            "total_files": 0,
            "total_items": 0,
            "inserted": 0,
            "duplicates": 0,
            "errors": []
        }
    
    def migrate_all(self, data_dir: Path = None):
        """
        Migrate all JSON files from data directory
        
        Args:
            data_dir: Path to data directory (defaults to DATA_DIR from settings)
        """
        if data_dir is None:
            data_dir = Path(DATA_DIR)
        
        print(f"🔍 Scanning for JSON files in: {data_dir}")
        print("=" * 60)
        
        # Find all JSON files recursively
        json_files = list(data_dir.glob("**/*.json"))
        
        if not json_files:
            print("⚠️  No JSON files found!")
            return
        
        print(f"📦 Found {len(json_files)} JSON files")
        print()
        
        for json_file in json_files:
            try:
                self._migrate_file(json_file)
            except Exception as e:
                error_msg = f"Error processing {json_file}: {str(e)}"
                print(f"❌ {error_msg}")
                self.stats["errors"].append(error_msg)
        
        self._print_summary()
    
    def _migrate_file(self, json_file: Path):
        """Migrate a single JSON file"""
        print(f"📄 Processing: {json_file.name}")
        
        with open(json_file, 'r', encoding='utf-8') as f:
            data = json.load(f)
        
        # Handle different JSON structures
        items_data = []
        
        if isinstance(data, dict):
            # Check for standard structure with 'items' key
            if 'items' in data:
                items_data = data['items']
            # Check for 'all_items' key
            elif 'all_items' in data:
                items_data = data['all_items']
            # Check for 'items_by_source' key
            elif 'items_by_source' in data:
                for source_items in data['items_by_source'].values():
                    items_data.extend(source_items)
        elif isinstance(data, list):
            items_data = data
        
        if not items_data:
            print(f"  ℹ️  No items found in file")
            return
        
        # Convert to ScrapedItem objects
        scraped_items = []
        for item_dict in items_data:
            try:
                # Create ScrapedItem from dictionary
                scraped_item = ScrapedItem(
                    title=item_dict.get('title', 'Unknown'),
                    url=item_dict.get('url', ''),
                    source=item_dict.get('source', 'unknown'),
                    description=item_dict.get('description'),
                    content=item_dict.get('content'),
                    posted_date=item_dict.get('posted_date'),
                    scraped_date=item_dict.get('scraped_date', 
                                               datetime.now().strftime("%Y-%m-%dT%H:%M:%S")),
                    keywords_matched=item_dict.get('keywords_matched', []),
                    categories=item_dict.get('categories', []),
                    metadata=item_dict.get('metadata', {})
                )
                scraped_items.append(scraped_item)
            except Exception as e:
                error_msg = f"Error parsing item in {json_file.name}: {str(e)}"
                self.stats["errors"].append(error_msg)
        
        # Insert into database
        if scraped_items:
            result = self.db.insert_articles_batch(scraped_items)
            
            self.stats["total_files"] += 1
            self.stats["total_items"] += len(scraped_items)
            self.stats["inserted"] += result["inserted"]
            self.stats["duplicates"] += result["duplicates"]
            
            print(f"  ✅ Inserted: {result['inserted']}, Duplicates: {result['duplicates']}")
    
    def _print_summary(self):
        """Print migration summary"""
        print()
        print("=" * 60)
        print("📊 MIGRATION SUMMARY")
        print("=" * 60)
        print(f"Files processed:     {self.stats['total_files']}")
        print(f"Total items:         {self.stats['total_items']}")
        print(f"Successfully inserted: {self.stats['inserted']}")
        print(f"Duplicates skipped:  {self.stats['duplicates']}")
        print(f"Errors:              {len(self.stats['errors'])}")
        
        if self.stats['errors']:
            print()
            print("⚠️  Errors encountered:")
            for error in self.stats['errors'][:10]:  # Show first 10 errors
                print(f"  - {error}")
            if len(self.stats['errors']) > 10:
                print(f"  ... and {len(self.stats['errors']) - 10} more")
        
        print("=" * 60)
        print()
        
        # Show database statistics
        db_stats = self.db.get_statistics()
        print(f"📈 Database now contains {db_stats['total_articles']} total articles")
        print(f"   Stored at: {db_stats['database_path']}")
        print()
        
        if db_stats['by_source']:
            print("📰 Articles by source:")
            for source, count in sorted(db_stats['by_source'].items(), 
                                       key=lambda x: x[1], reverse=True):
                print(f"   {source:20s}: {count:4d} articles")


def main():
    """Main migration function"""
    print()
    print("╔═══════════════════════════════════════════════════════════╗")
    print("║        JSON to SQLite Migration Tool                      ║")
    print("╚═══════════════════════════════════════════════════════════╝")
    print()
    
    # Initialize database and migrator
    db = DatabaseManager()
    migrator = JSONMigrator(db)
    
    # Run migration
    migrator.migrate_all()
    
    print("✨ Migration complete!")
    print()


if __name__ == "__main__":
    main()
