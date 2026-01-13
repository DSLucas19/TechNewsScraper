"""
Quick example script demonstrating database usage
Run this to see how to interact with the news database
"""

import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent))

from src.database import DatabaseManager
from datetime import datetime, timedelta


def main():
    """Demonstrate database features"""
    
    print("\n" + "=" * 60)
    print("📊 News Database - Usage Examples")
    print("=" * 60)
    
    # Initialize database
    db = DatabaseManager()
    
    # Example 1: Get total article count
    print("\n📈 Example 1: Total Articles")
    print("-" * 60)
    total = db.get_total_articles()
    print(f"Total articles in database: {total}")
    
    # Example 2: Get latest articles
    print("\n📰 Example 2: Latest Articles (Last 10)")
    print("-" * 60)
    latest = db.get_latest_articles(limit=10)
    for i, article in enumerate(latest, 1):
        print(f"{i}. {article['title'][:60]}...")
        print(f"   Source: {article['source']} | Date: {article['scraped_date'][:10]}")
    
    # Example 3: Search by source
    print("\n🔍 Example 3: Search by Source")
    print("-" * 60)
    sources = db.get_statistics()['by_source']
    if sources:
        first_source = list(sources.keys())[0]
        results = db.search_articles(source=first_source, limit=5)
        print(f"Found {len(results)} articles from '{first_source}':")
        for article in results:
            print(f"  • {article['title'][:60]}...")
    else:
        print("No articles from any source yet")
    
    # Example 4: Search by category
    print("\n📂 Example 4: Search by Category")
    print("-" * 60)
    categories = db.get_statistics()['by_category']
    if categories:
        first_category = list(categories.keys())[0]
        results = db.search_articles(category=first_category, limit=5)
        print(f"Found {len(results)} articles in category '{first_category}':")
        for article in results:
            print(f"  • {article['title'][:60]}...")
    else:
        print("No categorized articles yet")
    
    # Example 5: Search by date range
    print("\n📅 Example 5: Articles from Last 7 Days")
    print("-" * 60)
    date_from = (datetime.now() - timedelta(days=7)).strftime("%Y-%m-%d")
    recent = db.search_articles(date_from=date_from, limit=20)
    print(f"Found {len(recent)} articles from the last 7 days")
    
    # Example 6: Statistics
    print("\n📊 Example 6: Database Statistics")
    print("-" * 60)
    stats = db.get_statistics()
    print(f"Total Articles:    {stats['total_articles']}")
    print(f"Unique Sources:    {len(stats['by_source'])}")
    print(f"Unique Categories: {len(stats['by_category'])}")
    
    if stats['by_source']:
        print("\nTop Sources:")
        for source, count in sorted(stats['by_source'].items(), 
                                   key=lambda x: x[1], reverse=True)[:5]:
            print(f"  • {source:20s}: {count:4d} articles")
    
    if stats['top_keywords']:
        print("\nTop Keywords:")
        for keyword, count in list(stats['top_keywords'].items())[:10]:
            print(f"  • {keyword:20s}: {count:4d} matches")
    
    # Example 7: Scrape history
    print("\n📜 Example 7: Recent Scrape Sessions")
    print("-" * 60)
    history = db.get_scrape_history(limit=5)
    if history:
        for session in history:
            print(f"  • {session['session_date']} | {session['source']:15s} | "
                  f"{session['total_items']} items | "
                  f"{session['execution_time_seconds']:.2f}s")
    else:
        print("No scrape history yet")
    
    print("\n" + "=" * 60)
    print("✅ Database Location: " + str(db.db_path))
    print("=" * 60 + "\n")


if __name__ == "__main__":
    main()
