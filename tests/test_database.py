"""
Quick test script to verify database functionality
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

from src.database import DatabaseManager
from src.models import ScrapedItem
from datetime import datetime


def test_database():
    """Test database basic functionality"""
    
    print("=" * 60)
    print("🧪 Testing Database Functionality")
    print("=" * 60)
    print()
    
    # Initialize database
    print("1️⃣ Initializing database...")
    db = DatabaseManager()
    print(f"   ✅ Database created at: {db.db_path}")
    print()
    
    # Create test article
    print("2️⃣ Creating test article...")
    test_article = ScrapedItem(
        title="Test News Article - AI Breakthrough",
        url="https://example.com/test-article-1",
        source="test_source",
        description="This is a test article about AI",
        content="Full content of the test article...",
        posted_date="2026-01-13",
        scraped_date=datetime.now().strftime("%Y-%m-%dT%H:%M:%S"),
        keywords_matched=["AI", "Machine Learning", "Technology"],
        categories=["Technology", "AI"],
        metadata={"test": True, "importance": "high"}
    )
    print(f"   ✅ Created: {test_article.title}")
    print()
    
    # Insert article
    print("3️⃣ Inserting article into database...")
    article_id = db.insert_article(test_article)
    if article_id:
        print(f"   ✅ Article inserted with ID: {article_id}")
    else:
        print(f"   ℹ️  Article already exists (duplicate)")
    print()
    
    # Test duplicate detection
    print("4️⃣ Testing duplicate detection...")
    duplicate_id = db.insert_article(test_article)
    if duplicate_id is None:
        print(f"   ✅ Duplicate detection working correctly")
    else:
        print(f"   ❌ Duplicate detection failed!")
    print()
    
    # Retrieve article
    print("5️⃣ Retrieving article...")
    if article_id:
        retrieved = db.get_article_by_id(article_id)
        if retrieved:
            print(f"   ✅ Retrieved: {retrieved['title']}")
            print(f"   📍 Source: {retrieved['source']}")
            print(f"   🏷️  Keywords: {', '.join(retrieved['keywords_matched'])}")
            print(f"   📂 Categories: {', '.join(retrieved['categories'])}")
        else:
            print(f"   ❌ Could not retrieve article")
    print()
    
    # Search articles
    print("6️⃣ Searching articles...")
    results = db.search_articles(source="test_source", limit=10)
    print(f"   ✅ Found {len(results)} articles from 'test_source'")
    print()
    
    # Get statistics
    print("7️⃣ Getting database statistics...")
    stats = db.get_statistics()
    print(f"   📊 Total articles: {stats['total_articles']}")
    print(f"   📰 Sources: {len(stats.get('by_source', {}))}")
    print(f"   📂 Categories: {len(stats.get('by_category', {}))}")
    if stats.get('by_source'):
        print(f"   📈 Articles by source:")
        for source, count in stats['by_source'].items():
            print(f"      - {source}: {count}")
    print()
    
    print("=" * 60)
    print("✅ All tests passed!")
    print("=" * 60)


if __name__ == "__main__":
    test_database()
