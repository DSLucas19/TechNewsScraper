import os
from pathlib import Path

# Base paths
BASE_DIR = Path(__file__).parent.parent
CONFIG_DIR = BASE_DIR / "config"
DATA_DIR = BASE_DIR / "data"
LOGS_DIR = BASE_DIR / "logs"
SRC_DIR = BASE_DIR / "src"

# Ensure directories exist
DATA_DIR.mkdir(exist_ok=True)
LOGS_DIR.mkdir(exist_ok=True)

# Configuration files
KEYWORDS_FILE = CONFIG_DIR / "keywords.json"
SCRAPER_CONFIG_FILE = CONFIG_DIR / "scraper_config.json"

# Logging
LOG_FILE = LOGS_DIR / "scraper.log"
LOG_LEVEL = "INFO"
LOG_FORMAT = "%(asctime)s - %(name)s - %(levelname)s - %(message)s"

# Selenium settings
HEADLESS_BROWSER = True
BROWSER_TIMEOUT = 30
PAGE_LOAD_TIMEOUT = 30
IMPLICIT_WAIT = 10

# User agents (rotate to avoid detection)
USER_AGENTS = [
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
    "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
    "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64; rv:121.0) Gecko/20100101 Firefox/121.0",
]

# Request settings
DEFAULT_DELAY = 3  # seconds between requests
REQUEST_TIMEOUT = 30
MAX_RETRIES = 3
RETRY_DELAY = 5

# Reddit API credentials (user should set these in .env file)
REDDIT_CLIENT_ID = os.getenv("REDDIT_CLIENT_ID", "")
REDDIT_CLIENT_SECRET = os.getenv("REDDIT_CLIENT_SECRET", "")
REDDIT_USER_AGENT = os.getenv("REDDIT_USER_AGENT", "ScholarshipScraper/1.0")

# Data settings
MAX_ITEMS_PER_SOURCE = 500
DEDUPLICATE_RESULTS = True
MIN_RELEVANCE_SCORE = 1  # Minimum number of keyword matches

# Database settings
USE_DATABASE = True  # Enable SQLite database storage
DATABASE_PATH = DATA_DIR / "news_database.db"
DB_ENABLE_FOREIGN_KEYS = True
DB_TIMEOUT = 30.0

# Date format
DATE_FORMAT = "%Y-%m-%d"
DATETIME_FORMAT = "%Y-%m-%dT%H:%M:%S"
