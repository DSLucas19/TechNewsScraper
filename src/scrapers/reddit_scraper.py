import praw
from typing import List
from datetime import datetime
from src.scrapers.base_scraper import BaseScraper
from src.models import ScrapedItem
from src.utils import clean_text, delay
from config.settings import REDDIT_CLIENT_ID, REDDIT_CLIENT_SECRET, REDDIT_USER_AGENT

class RedditScraper(BaseScraper):
    """Scraper for Reddit using PRAW (Python Reddit API Wrapper)"""
    
    def __init__(self):
        super().__init__("reddit")
        self.reddit = None
        self._initialize_reddit()
    
    def _initialize_reddit(self):
        """Initialize Reddit API client"""
        if not REDDIT_CLIENT_ID or not REDDIT_CLIENT_SECRET:
            self.log_error("Reddit credentials not found in environment variables")
            self.log_error("Please set REDDIT_CLIENT_ID and REDDIT_CLIENT_SECRET in .env file")
            return
        
        try:
            self.reddit = praw.Reddit(
                client_id=REDDIT_CLIENT_ID,
                client_secret=REDDIT_CLIENT_SECRET,
                user_agent=REDDIT_USER_AGENT
            )
            self.log_progress("Reddit API initialized successfully")
        except Exception as e:
            self.log_error("Failed to initialize Reddit API", e)
    
    def scrape(self) -> List[ScrapedItem]:
        """
        Scrape posts from configured subreddits
        
        Returns:
            List of ScrapedItem objects
        """
        if not self.reddit:
            self.log_error("Reddit API not initialized")
            return []
        
        subreddits = self.config.get('subreddits', [])
        time_filter = self.config.get('time_filter', 'week')
        sort_by = self.config.get('sort_by', 'new')
        max_posts = self.config.get('max_posts_per_subreddit', 50)
        
        all_items = []
        
        for subreddit_name in subreddits:
            try:
                self.log_progress(f"Scraping r/{subreddit_name}...")
                subreddit = self.reddit.subreddit(subreddit_name)
                
                # Get posts based on sort method
                if sort_by == 'hot':
                    posts = subreddit.hot(limit=max_posts)
                elif sort_by == 'top':
                    posts = subreddit.top(time_filter=time_filter, limit=max_posts)
                else:  # 'new'
                    posts = subreddit.new(limit=max_posts)
                
                for post in posts:
                    item = self._parse_post(post, subreddit_name)
                    if item:
                        all_items.append(item)
                
                self.log_progress(f"Scraped {len(all_items)} posts from r/{subreddit_name}")
                
                # Delay between subreddits
                delay(self.config.get('delay_between_requests', 2))
                
            except Exception as e:
                self.log_error(f"Error scraping r/{subreddit_name}", e)
        
        self.log_progress(f"Total posts scraped: {len(all_items)}")
        return all_items
    
    def _parse_post(self, post, subreddit_name: str) -> ScrapedItem:
        """
        Parse a Reddit post into a ScrapedItem
        
        Args:
            post: PRAW post object
            subreddit_name: Name of the subreddit
        
        Returns:
            ScrapedItem object
        """
        try:
            # Get post content (selftext for text posts, url for link posts)
            content = clean_text(post.selftext) if post.is_self else None
            
            # Convert timestamp to ISO format
            posted_date = datetime.fromtimestamp(post.created_utc).strftime("%Y-%m-%d")
            
            item = ScrapedItem(
                title=clean_text(post.title),
                url=f"https://reddit.com{post.permalink}",
                source="reddit",
                description=content[:500] if content else None,  # First 500 chars
                content=content,
                posted_date=posted_date,
                metadata={
                    "subreddit": subreddit_name,
                    "score": post.score,
                    "num_comments": post.num_comments,
                    "author": str(post.author) if post.author else "[deleted]",
                    "flair": post.link_flair_text,
                    "is_self": post.is_self
                }
            )
            
            return item
            
        except Exception as e:
            self.log_error(f"Error parsing post {post.id}", e)
            return None
