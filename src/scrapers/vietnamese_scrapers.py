import requests
from bs4 import BeautifulSoup
from typing import List
from src.scrapers.base_scraper import BaseScraper
from src.models import ScrapedItem
from src.utils import clean_text, delay, get_random_user_agent, parse_date

class VietgeniusScraper(BaseScraper):
    """Scraper for Vietgenius.vn"""
    
    def __init__(self):
        super().__init__("vietgenius_vn")
    
    def scrape(self) -> List[ScrapedItem]:
        """
        Scrape content from Vietgenius.vn
        
        Returns:
            List of ScrapedItem objects
        """
        base_url = self.config.get('base_url', 'https://vietgenius.vn/')
        sections = self.config.get('sections', ['hoc-bong', 'cuoc-thi'])
        max_pages = self.config.get('max_pages', 5)
        
        all_items = []
        
        for section in sections:
            self.log_progress(f"Scraping section: {section}")
            
            for page in range(1, max_pages + 1):
                try:
                    url = f"{base_url}{section}/" if page == 1 else f"{base_url}{section}/page/{page}/"
                    
                    headers = {'User-Agent': get_random_user_agent()}
                    response = requests.get(url, headers=headers, timeout=30)
                    response.raise_for_status()
                    
                    soup = BeautifulSoup(response.content, 'html.parser')
                    items = self._extract_items(soup, section)
                    
                    all_items.extend(items)
                    self.log_progress(f"Found {len(items)} items on {section} page {page}")
                    
                    delay(self.config.get('delay_between_requests', 3))
                    
                except Exception as e:
                    self.log_error(f"Error scraping {section} page {page}", e)
        
        self.log_progress(f"Total items scraped: {len(all_items)}")
        return all_items
    
    def _extract_items(self, soup: BeautifulSoup, section: str) -> List[ScrapedItem]:
        """Extract items from page"""
        items = []
        
        # Adjust selectors based on actual site structure
        item_elements = soup.find_all('article') or \
                       soup.find_all('div', class_='post') or \
                       soup.find_all('div', class_='item')
        
        for elem in item_elements:
            try:
                # Title and link
                title_elem = elem.find('h2') or elem.find('h3') or elem.find('a', class_='title')
                if not title_elem:
                    continue
                
                title = clean_text(title_elem.get_text())
                
                link_elem = title_elem.find('a') or elem.find('a')
                url = link_elem.get('href') if link_elem else None
                
                # Make URL absolute if relative
                if url and not url.startswith('http'):
                    url = f"https://vietgenius.vn{url}"
                
                # Description
                desc_elem = elem.find('div', class_='excerpt') or elem.find('p')
                description = clean_text(desc_elem.get_text()) if desc_elem else None
                
                # Date
                date_elem = elem.find('time') or elem.find('span', class_='date')
                posted_date = None
                if date_elem:
                    date_text = date_elem.get('datetime') or date_elem.get_text()
                    posted_date = parse_date(date_text)
                
                item = ScrapedItem(
                    title=title,
                    url=url,
                    source="vietgenius_vn",
                    description=description,
                    posted_date=posted_date,
                    metadata={
                        "section": section,
                        "language": "vi",
                        "region": "Vietnam"
                    }
                )
                
                items.append(item)
                
            except Exception as e:
                self.log_error("Error parsing item", e)
        
        return items


class YouthScraper(BaseScraper):
    """Scraper for Youth.com.vn"""
    
    def __init__(self):
        super().__init__("youth_com_vn")
    
    def scrape(self) -> List[ScrapedItem]:
        """
        Scrape content from Youth.com.vn
        
        Returns:
            List of ScrapedItem objects
        """
        base_url = self.config.get('base_url', 'https://youth.com.vn/')
        categories = self.config.get('categories', ['giao-duc', 'cong-nghe'])
        max_pages = self.config.get('max_pages', 5)
        
        all_items = []
        
        for category in categories:
            self.log_progress(f"Scraping category: {category}")
            
            for page in range(1, max_pages + 1):
                try:
                    url = f"{base_url}{category}/" if page == 1 else f"{base_url}{category}/page/{page}/"
                    
                    headers = {'User-Agent': get_random_user_agent()}
                    response = requests.get(url, headers=headers, timeout=30)
                    response.raise_for_status()
                    
                    soup = BeautifulSoup(response.content, 'html.parser')
                    items = self._extract_articles(soup, category)
                    
                    all_items.extend(items)
                    self.log_progress(f"Found {len(items)} articles on {category} page {page}")
                    
                    delay(self.config.get('delay_between_requests', 3))
                    
                except Exception as e:
                    self.log_error(f"Error scraping {category} page {page}", e)
        
        self.log_progress(f"Total articles scraped: {len(all_items)}")
        return all_items
    
    def _extract_articles(self, soup: BeautifulSoup, category: str) -> List[ScrapedItem]:
        """Extract articles from page"""
        items = []
        
        article_elements = soup.find_all('article') or soup.find_all('div', class_='post')
        
        for elem in article_elements:
            try:
                # Title and link
                title_elem = elem.find('h2') or elem.find('h3')
                if not title_elem:
                    continue
                
                title = clean_text(title_elem.get_text())
                
                link_elem = title_elem.find('a') or elem.find('a')
                url = link_elem.get('href') if link_elem else None
                
                if url and not url.startswith('http'):
                    url = f"https://youth.com.vn{url}"
                
                # Description
                desc_elem = elem.find('div', class_='excerpt') or elem.find('p')
                description = clean_text(desc_elem.get_text()) if desc_elem else None
                
                # Date
                date_elem = elem.find('time') or elem.find('span', class_='date')
                posted_date = None
                if date_elem:
                    date_text = date_elem.get('datetime') or date_elem.get_text()
                    posted_date = parse_date(date_text)
                
                item = ScrapedItem(
                    title=title,
                    url=url,
                    source="youth_com_vn",
                    description=description,
                    posted_date=posted_date,
                    metadata={
                        "category": category,
                        "language": "vi",
                        "region": "Vietnam"
                    }
                )
                
                items.append(item)
                
            except Exception as e:
                self.log_error("Error parsing article", e)
        
        return items
