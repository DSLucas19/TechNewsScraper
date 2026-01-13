"""
Flask web server to display scraped news data
Accessible on http://localhost:8080
"""

from flask import Flask, jsonify, render_template, request
from pathlib import Path
import json
from datetime import datetime, timedelta
from typing import List, Dict
import os
from dotenv import load_dotenv

app = Flask(__name__)

# Configuration
DATA_DIR = Path("data")
load_dotenv()

# Configure Google AI
GOOGLE_API_KEY = os.getenv("GOOGLE_API_KEY")
if GOOGLE_API_KEY:
    try:
        import google.generativeai as genai
        genai.configure(api_key=GOOGLE_API_KEY)
        model = genai.GenerativeModel('gemma-3-12b-it')
        print("✅ Google AI (Gemma 3 12B) configured successfully")
    except Exception as e:
        print(f"⚠️ Failed to configure Google AI: {e}")
        model = None
else:
    print("⚠️ GOOGLE_API_KEY not found in .env file")
    model = None

class NewsDataLoader:
    """Load and manage scraped news data from database or JSON files"""
    
    def __init__(self):
        self.data_dir = DATA_DIR
        
        # Try to use database if available
        try:
            from config.settings import USE_DATABASE
            if USE_DATABASE:
                from src.database import DatabaseManager
                self.db = DatabaseManager()
                self.use_database = True
                print("✅ Using SQLite database for data queries")
            else:
                self.db = None
                self.use_database = False
                print("📄 Using JSON files for data queries")
        except Exception as e:
            print(f"⚠️  Database not available, using JSON fallback: {e}")
            self.db = None
            self.use_database = False
        
    def get_all_dates(self) -> List[str]:
        """Get all available dates with data"""
        if not self.data_dir.exists():
            return []
        
        dates = []
        for item in self.data_dir.iterdir():
            if item.is_dir() and item.name.count('-') == 2:
                dates.append(item.name)
        
        return sorted(dates, reverse=True)
    
    def load_data_for_date(self, date_str: str) -> Dict:
        """Load all data for a specific date"""
        date_dir = self.data_dir / date_str
        if not date_dir.exists():
            return {"items": [], "metadata": {}}
        
        all_items = []
        metadata = {}
        
        # Try to load all_results.json first
        all_results_file = date_dir / "all_results.json"
        if all_results_file.exists():
            try:
                with open(all_results_file, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                    return {
                        "items": data.get("all_items", []),
                        "metadata": {
                            "generated_at": data.get("generated_at"),
                            "total_items": data.get("total_items", 0),
                            "sources": data.get("sources", {})
                        }
                    }
            except Exception as e:
                print(f"Error loading all_results.json: {e}")
        
        # Otherwise, load individual source files
        for file_path in date_dir.glob("*.json"):
            if file_path.name == "all_results.json":
                continue
                
            try:
                with open(file_path, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                    items = data.get("items", [])
                    all_items.extend(items)
                    
                    source_name = file_path.stem
                    metadata[source_name] = data.get("scrape_metadata", {})
            except Exception as e:
                print(f"Error loading {file_path}: {e}")
        
        return {
            "items": all_items,
            "metadata": metadata
        }
    
    def get_all_news(self, limit: int = None, source: str = None, 
                     category: str = None, days_back: int = 7) -> Dict:
        """Get all news items with optional filtering"""
        
        # Use database if available
        if self.use_database and self.db:
            return self._get_news_from_database(limit, source, category, days_back)
        
        # Fallback to JSON files
        return self._get_news_from_json(limit, source, category, days_back)
    
    def _get_news_from_database(self, limit, source, category, days_back) -> Dict:
        """Get news from SQLite database"""
        # Calculate date range
        date_from = (datetime.now() - timedelta(days=days_back)).strftime("%Y-%m-%d")
        
        # Query database
        items = self.db.search_articles(
            source=source,
            category=category,
            date_from=date_from,
            limit=limit or 1000,
            offset=0
        )
        
        return {
            "items": items,
            "total": len(items),
            "sources": self._get_unique_sources(items),
            "categories": self._get_unique_categories(items)
        }
    
    def _get_news_from_json(self, limit, source, category, days_back) -> Dict:
        """Get news from JSON files (legacy/fallback method)"""
        all_items = []
        
        # Get dates within the range
        dates = self.get_all_dates()
        cutoff_date = (datetime.now() - timedelta(days=days_back)).strftime("%Y-%m-%d")
        dates = [d for d in dates if d >= cutoff_date]
        
        # Load data from all dates
        for date_str in dates:
            data = self.load_data_for_date(date_str)
            items = data.get("items", [])
            
            # Apply filters
            for item in items:
                # Source filter
                if source and item.get("source") != source:
                    continue
                
                # Category filter
                if category:
                    item_categories = item.get("categories", [])
                    if category not in item_categories:
                        continue
                
                all_items.append(item)
        
        # Sort by scraped date (newest first)
        all_items.sort(key=lambda x: x.get("scraped_date", ""), reverse=True)
        
        # Apply limit
        if limit:
            all_items = all_items[:limit]
        
        return {
            "items": all_items,
            "total": len(all_items),
            "sources": self._get_unique_sources(all_items),
            "categories": self._get_unique_categories(all_items)
        }
    
    def _get_unique_sources(self, items: List[Dict]) -> List[str]:
        """Get unique sources from items"""
        sources = set()
        for item in items:
            sources.add(item.get("source", "unknown"))
        return sorted(list(sources))
    
    def _get_unique_categories(self, items: List[Dict]) -> List[str]:
        """Get unique categories from items"""
        categories = set()
        for item in items:
            for cat in item.get("categories", []):
                categories.add(cat)
        return sorted(list(categories))
    
    def get_statistics(self) -> Dict:
        """Get statistics about scraped data"""
        
        # Initialize default structure
        stats = {
            "total_items": 0,
            "sources": [],
            "categories": [],
            "by_source": {},
            "by_category": {},
            "by_date": {}
        }
        
        # Use database statistics if available
        if self.use_database and self.db:
            db_stats = self.db.get_statistics()
            
            # Map DB stats to expected format
            stats["total_items"] = db_stats.get("total_articles", 0)
            stats["by_source"] = db_stats.get("by_source", {})
            stats["by_category"] = db_stats.get("by_category", {})
            stats["by_date"] = db_stats.get("articles_per_day", {})
            
            # Create lists for dropdowns
            stats["sources"] = sorted(list(stats["by_source"].keys()))
            stats["categories"] = sorted(list(stats["by_category"].keys()))
            
            return stats
        
        # Fallback to JSON-based statistics
        all_news = self.get_all_news(days_back=30)
        items = all_news["items"]
        
        # Count by source
        by_source = {}
        by_category = {}
        by_date = {}
        
        for item in items:
            source = item.get("source", "unknown")
            by_source[source] = by_source.get(source, 0) + 1
            
            for cat in item.get("categories", []):
                by_category[cat] = by_category.get(cat, 0) + 1
            
            date = item.get("scraped_date", "")[:10]  # Get YYYY-MM-DD
            by_date[date] = by_date.get(date, 0) + 1
        
        return {
            "total_items": len(items),
            "by_source": by_source,
            "by_category": by_category,
            "by_date": dict(sorted(by_date.items(), reverse=True)[:7]),  # Last 7 days
            "sources": all_news["sources"],
            "categories": all_news["categories"]
        }


# Initialize data loader
data_loader = NewsDataLoader()


# API Routes
@app.route('/api/news')
def api_news():
    """Get all news with filtering"""
    source = request.args.get('source')
    category = request.args.get('category')
    limit = request.args.get('limit', type=int)
    days_back = request.args.get('days_back', default=7, type=int)
    
    news_data = data_loader.get_all_news(
        limit=limit,
        source=source,
        category=category,
        days_back=days_back
    )
    
    return jsonify(news_data)


@app.route('/api/statistics')
def api_statistics():
    """Get statistics about scraped data"""
    stats = data_loader.get_statistics()
    return jsonify(stats)


@app.route('/api/summarize', methods=['POST'])
def api_summarize():
    """Summarize news content using Google AI"""
    if not model:
        return jsonify({"error": "Google AI not configured. Please check server logs and .env file."}), 503
    
    try:
        data = request.json
        title = data.get('title', '')
        description = data.get('description', '')
        content = data.get('content', '')
        
        # Construct prompt
        text_to_summarize = f"Title: {title}\n\nDescription: {description}\n\nContent: {content}"
        prompt = f"""
        Hãy cung cấp một bản tóm tắt ngắn gọn và đầy đủ thông tin về bài viết tin tức sau đây bằng tiếng Việt. 
        Tập trung vào những điểm chính và thông tin quan trọng nhất.
        
        {text_to_summarize}
        
        Tóm tắt (bằng tiếng Việt):
        """
        
        # Generate summary
        response = model.generate_content(prompt)
        summary = response.text
        
        return jsonify({"summary": summary})
        
    except Exception as e:
        print(f"Error generating summary: {e}")
        return jsonify({"error": f"Failed to generate summary: {str(e)}"}), 500


@app.route('/api/overview', methods=['POST'])
def api_overview():
    """Generate overview summary of multiple news items"""
    if not model:
        return jsonify({"error": "Google AI not configured. Please check server logs and .env file."}), 503
    
    try:
        data = request.json
        items = data.get('items', [])
        
        if not items:
            return jsonify({"overview": "Không có tin tức để phân tích."})
        
        # Build summary of all items
        items_summary = []
        for i, item in enumerate(items[:20], 1):  # Limit to 20 items to avoid token limits
            title = item.get('title', 'No title')
            categories = ', '.join(item.get('categories', []))
            items_summary.append(f"{i}. {title} ({categories})")
        
        items_text = '\n'.join(items_summary)
        
        prompt = f"""
        Bạn là một nhà phân tích tin tức. Hãy phân tích danh sách {len(items)} tin tức sau đây và cung cấp:
        
        1. **Tổng quan chủ đề chính**: Những chủ đề nào đang được quan tâm nhất?
        2. **Điểm đáng chú ý**: Tin tức nào quan trọng và tại sao?
        3. **Xu hướng**: Có xu hướng hay pattern nào nổi bật không?
        
        Danh sách tin tức:
        {items_text}
        
        Hãy trả lời bằng tiếng Việt, ngắn gọn và dễ hiểu (3-5 đoạn văn).
        """
        
        # Generate overview
        response = model.generate_content(prompt)
        overview = response.text
        
        return jsonify({"overview": overview})
        
    except Exception as e:
        print(f"Error generating overview: {e}")
        return jsonify({"error": f"Failed to generate overview: {str(e)}"}), 500


@app.route('/')
def index():
    """Main page"""
    return render_template('index.html')


if __name__ == '__main__':
    # Create templates directory if it doesn't exist
    templates_dir = Path("templates")
    templates_dir.mkdir(exist_ok=True)
    
    print("=" * 60)
    print("🌐 News Scraper Web UI Starting...")
    print("=" * 60)
    print(f"📊 Data directory: {DATA_DIR.absolute()}")
    print(f"🌍 Access the UI at: http://localhost:8080")
    print("=" * 60)
    
    app.run(host='0.0.0.0', port=8080, debug=True)
