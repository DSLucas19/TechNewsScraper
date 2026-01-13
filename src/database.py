import sqlite3
from pathlib import Path
from datetime import datetime
from typing import List, Dict, Optional, Tuple, Any
from contextlib import contextmanager
import json

from src.models import ScrapedItem, ScrapeMetadata


class DatabaseManager:
    """Manage SQLite database for news articles"""
    
    def __init__(self, db_path: str = None):
        """
        Initialize database manager
        
        Args:
            db_path: Path to SQLite database file
        """
        if db_path is None:
            from config.settings import DATABASE_PATH
            db_path = DATABASE_PATH
        
        self.db_path = Path(db_path)
        self.db_path.parent.mkdir(exist_ok=True, parents=True)
        
        # Initialize database and create tables
        self.create_tables()
    
    @contextmanager
    def get_connection(self):
        """Context manager for database connections"""
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row  # Enable column access by name
        conn.execute("PRAGMA foreign_keys = ON")  # Enable foreign key constraints
        try:
            yield conn
            conn.commit()
        except Exception as e:
            conn.rollback()
            raise e
        finally:
            conn.close()
    
    def create_tables(self):
        """Create database schema with all necessary tables and indexes"""
        with self.get_connection() as conn:
            cursor = conn.cursor()
            
            # Articles table - main storage for scraped items
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS articles (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    hash TEXT UNIQUE NOT NULL,
                    title TEXT NOT NULL,
                    url TEXT NOT NULL,
                    source TEXT NOT NULL,
                    description TEXT,
                    content TEXT,
                    posted_date TEXT,
                    scraped_date TEXT NOT NULL,
                    metadata TEXT,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            """)
            
            # Keywords table - many-to-many relationship
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS keywords (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    article_id INTEGER NOT NULL,
                    keyword TEXT NOT NULL,
                    FOREIGN KEY (article_id) REFERENCES articles(id) ON DELETE CASCADE,
                    UNIQUE(article_id, keyword)
                )
            """)
            
            # Categories table - many-to-many relationship
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS categories (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    article_id INTEGER NOT NULL,
                    category TEXT NOT NULL,
                    FOREIGN KEY (article_id) REFERENCES articles(id) ON DELETE CASCADE,
                    UNIQUE(article_id, category)
                )
            """)
            
            # Scrape sessions table - track scraping metadata
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS scrape_sessions (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    session_date TEXT NOT NULL,
                    source TEXT NOT NULL,
                    total_items INTEGER NOT NULL,
                    execution_time_seconds REAL,
                    errors TEXT,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            """)
            
            # Sources table - track source statistics
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS sources (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    name TEXT UNIQUE NOT NULL,
                    total_articles INTEGER DEFAULT 0,
                    last_scraped TEXT,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            """)
            
            # Summaries cache table for AI-generated summaries
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS summaries (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    content_hash TEXT UNIQUE NOT NULL,
                    summary TEXT NOT NULL,
                    created_at TEXT NOT NULL
                )
            """)
            
            # Create indexes for better query performance
            cursor.execute("CREATE INDEX IF NOT EXISTS idx_articles_hash ON articles(hash)")
            cursor.execute("CREATE INDEX IF NOT EXISTS idx_articles_source ON articles(source)")
            cursor.execute("CREATE INDEX IF NOT EXISTS idx_articles_posted_date ON articles(posted_date)")
            cursor.execute("CREATE INDEX IF NOT EXISTS idx_articles_scraped_date ON articles(scraped_date)")
            cursor.execute("CREATE INDEX IF NOT EXISTS idx_keywords_keyword ON keywords(keyword)")
            cursor.execute("CREATE INDEX IF NOT EXISTS idx_categories_category ON categories(category)")
            cursor.execute("CREATE INDEX IF NOT EXISTS idx_scrape_sessions_source ON scrape_sessions(source)")
            
            conn.commit()
    
    def insert_article(self, item: ScrapedItem) -> Optional[int]:
        """
        Insert a single article into the database
        
        Args:
            item: ScrapedItem object to insert
        
        Returns:
            Article ID if inserted, None if duplicate
        """
        article_hash = item.generate_hash()
        
        with self.get_connection() as conn:
            cursor = conn.cursor()
            
            # Check if article already exists
            cursor.execute("SELECT id FROM articles WHERE hash = ?", (article_hash,))
            if cursor.fetchone():
                return None  # Duplicate, skip
            
            # Insert article
            cursor.execute("""
                INSERT INTO articles (hash, title, url, source, description, content, 
                                     posted_date, scraped_date, metadata)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                article_hash,
                item.title,
                item.url,
                item.source,
                item.description,
                item.content,
                item.posted_date,
                item.scraped_date,
                json.dumps(item.metadata)
            ))
            
            article_id = cursor.lastrowid
            
            # Insert keywords
            for keyword in item.keywords_matched:
                cursor.execute("""
                    INSERT OR IGNORE INTO keywords (article_id, keyword)
                    VALUES (?, ?)
                """, (article_id, keyword))
            
            # Insert categories
            for category in item.categories:
                cursor.execute("""
                    INSERT OR IGNORE INTO categories (article_id, category)
                    VALUES (?, ?)
                """, (article_id, category))
            
            # Update source statistics
            self._update_source_stats(cursor, item.source)
            
            return article_id
    
    def insert_articles_batch(self, items: List[ScrapedItem]) -> Dict[str, int]:
        """
        Insert multiple articles in a batch operation
        
        Args:
            items: List of ScrapedItem objects
        
        Returns:
            Dictionary with statistics (inserted, duplicates, total)
        """
        inserted = 0
        duplicates = 0
        
        for item in items:
            result = self.insert_article(item)
            if result is not None:
                inserted += 1
            else:
                duplicates += 1
        
        return {
            "total": len(items),
            "inserted": inserted,
            "duplicates": duplicates
        }
    
    def _update_source_stats(self, cursor, source_name: str):
        """Update source statistics table"""
        cursor.execute("""
            INSERT INTO sources (name, total_articles, last_scraped, updated_at)
            VALUES (?, 1, ?, CURRENT_TIMESTAMP)
            ON CONFLICT(name) DO UPDATE SET
                total_articles = total_articles + 1,
                last_scraped = excluded.last_scraped,
                updated_at = CURRENT_TIMESTAMP
        """, (source_name, datetime.now().strftime("%Y-%m-%dT%H:%M:%S")))
    
    def get_article_by_hash(self, article_hash: str) -> Optional[Dict]:
        """
        Retrieve article by hash
        
        Args:
            article_hash: Hash of the article
        
        Returns:
            Article data or None if not found
        """
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT * FROM articles WHERE hash = ?", (article_hash,))
            row = cursor.fetchone()
            
            if row:
                return dict(row)
            return None
    
    def get_article_by_id(self, article_id: int) -> Optional[Dict]:
        """
        Retrieve article by ID with keywords and categories
        
        Args:
            article_id: Article ID
        
        Returns:
            Complete article data with keywords and categories
        """
        with self.get_connection() as conn:
            cursor = conn.cursor()
            
            # Get article
            cursor.execute("SELECT * FROM articles WHERE id = ?", (article_id,))
            row = cursor.fetchone()
            
            if not row:
                return None
            
            article = dict(row)
            
            # Get keywords
            cursor.execute("SELECT keyword FROM keywords WHERE article_id = ?", (article_id,))
            article['keywords_matched'] = [r['keyword'] for r in cursor.fetchall()]
            
            # Get categories
            cursor.execute("SELECT category FROM categories WHERE article_id = ?", (article_id,))
            article['categories'] = [r['category'] for r in cursor.fetchall()]
            
            # Parse metadata
            if article.get('metadata'):
                article['metadata'] = json.loads(article['metadata'])
            
            return article
    
    def search_articles(
        self,
        source: Optional[str] = None,
        keyword: Optional[str] = None,
        category: Optional[str] = None,
        date_from: Optional[str] = None,
        date_to: Optional[str] = None,
        limit: int = 100,
        offset: int = 0,
        order_by: str = "scraped_date DESC"
    ) -> List[Dict]:
        """
        Search articles with various filters
        
        Args:
            source: Filter by source name
            keyword: Filter by keyword
            category: Filter by category
            date_from: Start date (YYYY-MM-DD)
            date_to: End date (YYYY-MM-DD)
            limit: Maximum number of results
            offset: Pagination offset
            order_by: SQL ORDER BY clause
        
        Returns:
            List of articles matching the criteria
        """
        with self.get_connection() as conn:
            cursor = conn.cursor()
            
            query = "SELECT DISTINCT a.* FROM articles a"
            conditions = []
            params = []
            
            # Join tables if filtering by keyword or category
            if keyword:
                query += " INNER JOIN keywords k ON a.id = k.article_id"
                conditions.append("k.keyword = ?")
                params.append(keyword)
            
            if category:
                query += " INNER JOIN categories c ON a.id = c.article_id"
                conditions.append("c.category = ?")
                params.append(category)
            
            # Add filters
            if source:
                conditions.append("a.source = ?")
                params.append(source)
            
            if date_from:
                conditions.append("a.scraped_date >= ?")
                params.append(date_from)
            
            if date_to:
                conditions.append("a.scraped_date <= ?")
                params.append(date_to)
            
            # Build WHERE clause
            if conditions:
                query += " WHERE " + " AND ".join(conditions)
            
            # Add ordering and pagination
            query += f" ORDER BY {order_by} LIMIT ? OFFSET ?"
            params.extend([limit, offset])
            
            cursor.execute(query, params)
            articles = [dict(row) for row in cursor.fetchall()]
            
            # Enrich with keywords and categories
            for article in articles:
                article_id = article['id']
                
                cursor.execute("SELECT keyword FROM keywords WHERE article_id = ?", (article_id,))
                article['keywords_matched'] = [r['keyword'] for r in cursor.fetchall()]
                
                cursor.execute("SELECT category FROM categories WHERE article_id = ?", (article_id,))
                article['categories'] = [r['category'] for r in cursor.fetchall()]
                
                if article.get('metadata'):
                    article['metadata'] = json.loads(article['metadata'])
            
            return articles
    
    def get_latest_articles(self, limit: int = 50, source: Optional[str] = None) -> List[Dict]:
        """
        Get the most recently scraped articles
        
        Args:
            limit: Number of articles to return
            source: Optional source filter
        
        Returns:
            List of latest articles
        """
        return self.search_articles(
            source=source,
            limit=limit,
            offset=0,
            order_by="scraped_date DESC"
        )
    
    def get_statistics(self) -> Dict:
        """
        Get comprehensive database statistics
        
        Returns:
            Dictionary with various statistics
        """
        with self.get_connection() as conn:
            cursor = conn.cursor()
            
            # Total articles
            cursor.execute("SELECT COUNT(*) as count FROM articles")
            total_articles = cursor.fetchone()['count']
            
            # Articles by source
            cursor.execute("""
                SELECT source, COUNT(*) as count 
                FROM articles 
                GROUP BY source 
                ORDER BY count DESC
            """)
            by_source = {row['source']: row['count'] for row in cursor.fetchall()}
            
            # Articles by category
            cursor.execute("""
                SELECT category, COUNT(*) as count 
                FROM categories 
                GROUP BY category 
                ORDER BY count DESC
            """)
            by_category = {row['category']: row['count'] for row in cursor.fetchall()}
            
            # Top keywords
            cursor.execute("""
                SELECT keyword, COUNT(*) as count 
                FROM keywords 
                GROUP BY keyword 
                ORDER BY count DESC 
                LIMIT 20
            """)
            top_keywords = {row['keyword']: row['count'] for row in cursor.fetchall()}
            
            # Articles per day (last 30 days)
            cursor.execute("""
                SELECT DATE(scraped_date) as date, COUNT(*) as count 
                FROM articles 
                WHERE scraped_date >= date('now', '-30 days')
                GROUP BY DATE(scraped_date) 
                ORDER BY date DESC
            """)
            articles_per_day = {row['date']: row['count'] for row in cursor.fetchall()}
            
            # Source statistics
            cursor.execute("SELECT * FROM sources ORDER BY total_articles DESC")
            source_stats = [dict(row) for row in cursor.fetchall()]
            
            return {
                "total_articles": total_articles,
                "by_source": by_source,
                "by_category": by_category,
                "top_keywords": top_keywords,
                "articles_per_day": articles_per_day,
                "source_stats": source_stats,
                "database_path": str(self.db_path)
            }
    
    def record_scrape_session(self, metadata: ScrapeMetadata):
        """
        Record a scraping session
        
        Args:
            metadata: ScrapeMetadata object
        """
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("""
                INSERT INTO scrape_sessions 
                (session_date, source, total_items, execution_time_seconds, errors)
                VALUES (?, ?, ?, ?, ?)
            """, (
                metadata.date,
                metadata.source,
                metadata.total_items,
                metadata.execution_time_seconds,
                json.dumps(metadata.errors)
            ))
    
    def get_scrape_history(self, source: Optional[str] = None, limit: int = 50) -> List[Dict]:
        """
        Get scraping session history
        
        Args:
            source: Optional source filter
            limit: Number of sessions to return
        
        Returns:
            List of scrape sessions
        """
        with self.get_connection() as conn:
            cursor = conn.cursor()
            
            query = "SELECT * FROM scrape_sessions"
            params = []
            
            if source:
                query += " WHERE source = ?"
                params.append(source)
            
            query += " ORDER BY created_at DESC LIMIT ?"
            params.append(limit)
            
            cursor.execute(query, params)
            sessions = [dict(row) for row in cursor.fetchall()]
            
            # Parse errors JSON
            for session in sessions:
                if session.get('errors'):
                    session['errors'] = json.loads(session['errors'])
            
            return sessions
    
    def delete_old_articles(self, days: int = 90) -> int:
        """
        Delete articles older than specified days
        
        Args:
            days: Number of days to keep
        
        Returns:
            Number of deleted articles
        """
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("""
                DELETE FROM articles 
                WHERE scraped_date < date('now', '-' || ? || ' days')
            """, (days,))
            return cursor.rowcount
    
    def get_total_articles(self) -> int:
        """Get total number of articles in database"""
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT COUNT(*) as count FROM articles")
            return cursor.fetchone()['count']
    
    def get_cached_summary(self, content_hash: str) -> str:
        """Get cached summary by content hash"""
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT summary FROM summaries WHERE content_hash = ?", (content_hash,))
            result = cursor.fetchone()
            return result['summary'] if result else None
    
    def cache_summary(self, content_hash: str, summary: str):
        """Cache a summary with content hash"""
        from datetime import datetime
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("""
                INSERT OR REPLACE INTO summaries (content_hash, summary, created_at)
                VALUES (?, ?, ?)
            """, (content_hash, summary, datetime.now().strftime("%Y-%m-%dT%H:%M:%S")))
