import logging
import random
import time
from typing import List
from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.chrome.options import Options
from webdriver_manager.chrome import ChromeDriverManager
from config.settings import USER_AGENTS, HEADLESS_BROWSER, PAGE_LOAD_TIMEOUT, IMPLICIT_WAIT
import re
from datetime import datetime

def setup_logging(name: str = "scraper", log_file: str = None) -> logging.Logger:
    """
    Configure logging for the scraper
    
    Args:
        name: Logger name
        log_file: Optional log file path
    
    Returns:
        Configured logger instance
    """
    logger = logging.getLogger(name)
    logger.setLevel(logging.INFO)
    
    # Console handler
    console_handler = logging.StreamHandler()
    console_handler.setLevel(logging.INFO)
    
    # File handler
    if log_file:
        file_handler = logging.FileHandler(log_file, encoding='utf-8')
        file_handler.setLevel(logging.DEBUG)
        formatter = logging.Formatter('%(asctime)s - %(name)s - %(levelname)s - %(message)s')
        file_handler.setFormatter(formatter)
        logger.addHandler(file_handler)
    
    # Console formatter
    console_formatter = logging.Formatter('%(levelname)s - %(message)s')
    console_handler.setFormatter(console_formatter)
    logger.addHandler(console_handler)
    
    return logger


def get_webdriver(headless: bool = HEADLESS_BROWSER) -> webdriver.Chrome:
    """
    Create and configure a Selenium WebDriver instance
    
    Args:
        headless: Whether to run browser in headless mode
    
    Returns:
        Configured Chrome WebDriver
    """
    chrome_options = Options()
    
    if headless:
        chrome_options.add_argument("--headless")
    
    chrome_options.add_argument("--no-sandbox")
    chrome_options.add_argument("--disable-dev-shm-usage")
    chrome_options.add_argument("--disable-blink-features=AutomationControlled")
    chrome_options.add_argument(f"user-agent={random.choice(USER_AGENTS)}")
    chrome_options.add_experimental_option("excludeSwitches", ["enable-automation"])
    chrome_options.add_experimental_option('useAutomationExtension', False)
    
    service = Service(ChromeDriverManager().install())
    driver = webdriver.Chrome(service=service, options=chrome_options)
    
    driver.set_page_load_timeout(PAGE_LOAD_TIMEOUT)
    driver.implicitly_wait(IMPLICIT_WAIT)
    
    return driver


def get_random_user_agent() -> str:
    """Get a random user agent from the list"""
    return random.choice(USER_AGENTS)


def clean_text(text: str) -> str:
    """
    Clean and normalize text content
    
    Args:
        text: Raw text to clean
    
    Returns:
        Cleaned text
    """
    if not text:
        return ""
    
    # Remove extra whitespace
    text = re.sub(r'\s+', ' ', text)
    
    # Remove leading/trailing whitespace
    text = text.strip()
    
    return text


def parse_date(date_string: str) -> str:
    """
    Attempt to parse various date formats into ISO format
    
    Args:
        date_string: Date string in various formats
    
    Returns:
        ISO formatted date string or original if parsing fails
    """
    if not date_string:
        return None
    
    # Common date formats
    formats = [
        "%Y-%m-%d",
        "%d/%m/%Y",
        "%m/%d/%Y",
        "%B %d, %Y",
        "%b %d, %Y",
        "%Y-%m-%dT%H:%M:%S",
        "%Y-%m-%d %H:%M:%S",
    ]
    
    for fmt in formats:
        try:
            parsed_date = datetime.strptime(date_string.strip(), fmt)
            return parsed_date.strftime("%Y-%m-%d")
        except ValueError:
            continue
    
    # If all formats fail, return original
    return date_string


def delay(seconds: int = None):
    """
    Sleep for a specified number of seconds (with optional randomness)
    
    Args:
        seconds: Base seconds to sleep (if None, uses random 2-4 seconds)
    """
    if seconds is None:
        seconds = random.uniform(2, 4)
    else:
        # Add small random variation
        seconds = seconds + random.uniform(-0.5, 0.5)
    
    time.sleep(max(0.5, seconds))


def truncate_text(text: str, max_length: int = 200) -> str:
    """
    Truncate text to specified length
    
    Args:
        text: Text to truncate
        max_length: Maximum length
    
    Returns:
        Truncated text with ellipsis if needed
    """
    if not text or len(text) <= max_length:
        return text
    
    return text[:max_length].rsplit(' ', 1)[0] + "..."


def normalize_url(url: str) -> str:
    """
    Normalize URL for comparison (remove tracking parameters, etc.)
    
    Args:
        url: URL to normalize
    
    Returns:
        Normalized URL
    """
    # Remove common tracking parameters
    url = re.sub(r'[?&](utm_|fbclid|gclid)[^&]*', '', url)
    
    # Remove trailing slashes
    url = url.rstrip('/')
    
    return url
