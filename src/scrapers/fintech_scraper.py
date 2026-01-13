import requests
from bs4 import BeautifulSoup
from typing import List
from src.scrapers.base_scraper import BaseScraper
from src.models import ScrapedItem
from src.utils import clean_text, delay, get_random_user_agent, parse_date

class FintechScraper(BaseScraper):
    """Scraper for Fintech News Vietnam/Asia"""
    
    def __init__(self):
        super().__init__("fintech_news")
    
    def scrape(self) -> List[ScrapedItem]:
        """
        Scrape articles from Fintech News
        
        Returns:
            List of ScrapedItem objects
        """
        base_url = self.config.get('base_url', 'https://fintechnews.sg/category/vietnam/')
        max_pages = self.config.get('max_pages', 5)
        
        all_items = []
        
        for page in range(1, max_pages + 1):
            try:
                url = f"{base_url}page/{page}/" if page > 1 else base_url
                self.log_progress(f"Scraping page {page}: {url}")
                
                headers = {'User-Agent': get_random_user_agent()}
                response = requests.get(url, headers=headers, timeout=30)
                response.raise_for_status()
                
                soup = BeautifulSoup(response.content, 'html.parser')
                articles = self._extract_articles(soup)
                
                all_items.extend(articles)
                self.log_progress(f"Found {len(articles)} articles on page {page}")
                
                delay(self.config.get('delay_between_requests', 3))
                
            except Exception as e:
                self.log_error(f"Error scraping page {page}", e)
        
        self.log_progress(f"Total articles scraped: {len(all_items)}")
        return all_items
    
    def _extract_articles(self, soup: BeautifulSoup) -> List[ScrapedItem]:
        """Extract article information from page soup"""
        articles = []
        
        # Find article elements - adjust selectors based on actual site structure
        article_elements = soup.find_all('article') or soup.find_all('div', class_='post')
        
        for article_elem in article_elements:
            try:
                # Extract title and link
                title_elem = article_elem.find('h2') or article_elem.find('h3')
                if not title_elem:
                    continue
                
                link_elem = title_elem.find('a') or article_elem.find('a')
                if not link_elem or not link_elem.get('href'):
                    continue
                
                title = clean_text(title_elem.get_text())
                url = link_elem.get('href')
                
                # Extract description/excerpt
                desc_elem = article_elem.find('div', class_='excerpt') or \
                           article_elem.find('p') or \
                           article_elem.find('div', class_='entry-content')
                description = clean_text(desc_elem.get_text()) if desc_elem else None
                
                # Extract date
                date_elem = article_elem.find('time') or \
                           article_elem.find('span', class_='date') or \
                           article_elem.find('div', class_='post-date')
                
                posted_date = None
                if date_elem:
                    date_text = date_elem.get('datetime') or date_elem.get_text()
                    posted_date = parse_date(date_text)
                
                item = ScrapedItem(
                    title=title,
                    url=url,
                    source="fintech_news",
                    description=description,
                    posted_date=posted_date,
                    metadata={
                        "region": "Vietnam/Asia"
                    }
                )
                
                articles.append(item)
                
            except Exception as e:
                self.log_error(f"Error parsing article", e)
        
        return articles
