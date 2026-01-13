# 📊 Database Feature

## Overview

The web scraper now includes a **SQLite database** for efficient storage and querying of all scraped news articles.

## Key Features

✅ **Automatic Storage**: All scraped articles are automatically saved to both JSON (backup) and SQLite database  
✅ **Deduplication**: Hash-based duplicate detection across all scraping sessions  
✅ **Advanced Search**: Filter by source, category, keywords, date range  
✅ **Statistics & Analytics**: Comprehensive statistics on articles, sources, and trends  
✅ **Fast Queries**: Indexed database for optimal performance  
✅ **Backward Compatible**: Falls back to JSON if database is disabled  

## Quick Start

### 1. Database is Auto-Created

The database is automatically initialized when you run the scraper:
```bash
python main.py
```

Database location: `data/news_database.db`

### 2. Migrate Existing JSON Data (Optional)

To import all your historical JSON data into the database:
```bash
python -m src.migrate_json_to_db
```

This will:
- Scan all JSON files in the `data/` directory
- Import articles with deduplication
- Show migration summary and statistics

### 3. Query the Database

The Flask web server (`server.py`) automatically uses the database for all queries:
```bash
python server.py
# Visit http://localhost:8080
```

## Database Schema

### Tables

**articles** - Main storage for news articles
- `id`: Primary key
- `hash`: Unique hash for deduplication
- `title`, `url`, `source`, `description`, `content`
- `posted_date`, `scraped_date`
- `metadata`: JSON field for additional data
- **Indexes**: hash, source, posted_date, scraped_date

**keywords** - Many-to-many relationship for matched keywords
- `article_id` → `articles.id`
- `keyword`: Matched keyword text

**categories** - Many-to-many relationship for categories
- `article_id` → `articles.id`
- `category`: Category name

**scrape_sessions** - Track scraping history
- Session metadata: date, source, items count, execution time, errors

**sources** - Source statistics
- Total articles per source
- Last scraped timestamp

## Configuration

Edit `config/settings.py`:

```python
# Enable/disable database
USE_DATABASE = True  # Set to False to use JSON only

# Database path
DATABASE_PATH = DATA_DIR / "news_database.db"
```

## API Usage

### Python API

```python
from src.database import DatabaseManager

db = DatabaseManager()

# Get latest articles
articles = db.get_latest_articles(limit=50)

# Search with filters
results = db.search_articles(
    source="reddit",
    category="AI",
    date_from="2026-01-01",
    limit=100
)

# Get statistics
stats = db.get_statistics()
print(f"Total articles: {stats['total_articles']}")
print(f"By source: {stats['by_source']}")
```

### REST API (via server.py)

```bash
# Get all news
GET /api/news?limit=50&days_back=7

# Filter by source
GET /api/news?source=reddit&limit=100

# Get statistics
GET /api/statistics
```

## Migration Script

Run the migration to import existing JSON data:

```bash
python -m src.migrate_json_to_db
```

**Output:**
```
🔍 Scanning for JSON files in: data/
📦 Found 15 JSON files

📄 Processing: reddit.json
  ✅ Inserted: 42, Duplicates: 0

...

📊 MIGRATION SUMMARY
Files processed:     15
Total items:         523
Successfully inserted: 520
Duplicates skipped:  3

📈 Database now contains 520 total articles
```

## Benefits

🚀 **Performance**: Much faster than scanning JSON files  
📦 **Organized**: Structured query language for complex filtering  
📊 **Analytics**: Built-in statistics and aggregations  
🔄 **Deduplication**: Automatic across all scraping sessions  
💾 **Persistent**: Single database file, easy to backup  
🔍 **Searchable**: Full-text search capabilities via SQL  

## Troubleshooting

**Issue**: Database not found
- **Solution**: Run scraper once or create manually via `python -m src.database`

**Issue**: Migration shows many duplicates
- **Solution**: This is normal if you've scraped the same articles multiple times

**Issue**: Want to reset database
- **Solution**: Delete `data/news_database.db` and restart scraper

## File Structure

```
src/
├── database.py              # DatabaseManager class
├── data_manager.py          # Updated to use database
├── migrate_json_to_db.py    # Migration script

config/
└── settings.py              # Database configuration

data/
└── news_database.db         # SQLite database (auto-created)
```
