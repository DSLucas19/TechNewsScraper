"""
Quick test script to verify the scraper setup
"""

import sys
from pathlib import Path

# Add src to path
sys.path.insert(0, str(Path(__file__).parent))

def test_imports():
    """Test that all modules can be imported"""
    print("Testing imports...")
    
    try:
        from src.models import ScrapedItem, ScrapeMetadata
        print("✓ Models imported")
    except Exception as e:
        print(f"✗ Error importing models: {e}")
        return False
    
    try:
        from src.utils import setup_logging, get_random_user_agent, clean_text
        print("✓ Utils imported")
    except Exception as e:
        print(f"✗ Error importing utils: {e}")
        return False
    
    try:
        from src.keyword_matcher import KeywordMatcher
        print("✓ Keyword matcher imported")
    except Exception as e:
        print(f"✗ Error importing keyword matcher: {e}")
        return False
    
    try:
        from src.data_manager import DataManager
        print("✓ Data manager imported")
    except Exception as e:
        print(f"✗ Error importing data manager: {e}")
        return False
    
    return True


def test_keyword_matching():
    """Test keyword matching functionality"""
    print("\nTesting keyword matching...")
    
    try:
        from src.keyword_matcher import KeywordMatcher
        
        matcher = KeywordMatcher()
        
        # Test text with keywords
        test_text = "Full scholarship opportunity for data science and machine learning students"
        result = matcher.analyze_text(test_text)
        
        print(f"  Test text: '{test_text[:50]}...'")
        print(f"  Keywords matched: {result['matched_keywords']}")
        print(f"  Categories: {result['categories']}")
        print(f"  Relevance score: {result['relevance_score']}")
        print(f"  Is relevant: {result['is_relevant']}")
        
        if result['is_relevant'] and len(result['matched_keywords']) > 0:
            print("✓ Keyword matching works")
            return True
        else:
            print("✗ Keyword matching may not be working correctly")
            return False
            
    except Exception as e:
        print(f"✗ Error testing keyword matching: {e}")
        return False


def test_data_models():
    """Test data models"""
    print("\nTesting data models...")
    
    try:
        from src.models import ScrapedItem
        
        item = ScrapedItem(
            title="Test Scholarship",
            url="https://example.com/scholarship",
            source="test",
            description="A test scholarship",
            keywords_matched=["scholarship", "data science"],
            categories=["scholarships", "data_science"]
        )
        
        # Test dict conversion
        item_dict = item.to_dict()
        
        # Test hash generation
        item_hash = item.generate_hash()
        
        print(f"  Item created: {item.title}")
        print(f"  Relevance score: {item.relevance_score}")
        print(f"  Hash: {item_hash[:16]}...")
        print("✓ Data models work")
        
        return True
        
    except Exception as e:
        print(f"✗ Error testing data models: {e}")
        return False


def main():
    """Run all tests"""
    print("=" * 60)
    print("Web Scraper Bot - Quick Test")
    print("=" * 60)
    
    results = []
    
    results.append(test_imports())
    results.append(test_keyword_matching())
    results.append(test_data_models())
    
    print("\n" + "=" * 60)
    if all(results):
        print("✓ All tests passed!")
        print("The scraper is ready to use.")
        print("\nNext steps:")
        print("1. Set up Reddit API credentials in .env file (optional)")
        print("2. Run 'python main.py' to start scraping")
    else:
        print("✗ Some tests failed")
        print("Please check the error messages above")
    print("=" * 60)


if __name__ == "__main__":
    main()
