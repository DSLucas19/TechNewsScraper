from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from typing import List
from src.scrapers.base_scraper import BaseScraper
from src.models import ScrapedItem
from src.utils import get_webdriver, clean_text, delay, parse_date

class ScholarshipsScraper(BaseScraper):
    """Scraper for Scholarships.com"""
    
    def __init__(self):
        super().__init__("scholarships_com")
        self.driver = None
    
    def scrape(self) -> List[ScrapedItem]:
        """
        Scrape scholarship listings from Scholarships.com
        
        Returns:
            List of ScrapedItem objects
        """
        try:
            self.driver = get_webdriver()
            base_url = self.config.get('base_url', 'https://www.scholarships.com')
            search_terms = self.config.get('search_terms', ['data-science', 'computer-science'])
            max_results = self.config.get('max_results', 100)
            
            all_items = []
            
            for search_term in search_terms:
                self.log_progress(f"Searching for: {search_term}")
                items = self._search_scholarships(search_term, max_results)
                all_items.extend(items)
                delay(self.config.get('delay_between_requests', 4))
            
            self.log_progress(f"Total scholarships scraped: {len(all_items)}")
            return all_items
            
        except Exception as e:
            self.log_error("Error in Scholarships.com scraper", e)
            return []
        finally:
            if self.driver:
                self.driver.quit()
    
    def _search_scholarships(self, search_term: str, max_results: int) -> List[ScrapedItem]:
        """Search for scholarships by term"""
        items = []
        
        try:
            # Navigate to search page (adjust URL based on actual site)
            search_url = f"https://www.scholarships.com/financial-aid/college-scholarships/scholarship-directory/academic-major/{search_term}"
            self.driver.get(search_url)
            
            delay(3)  # Wait for page load
            
            # Extract scholarship listings - adjust selectors based on actual site
            scholarship_elements = self.driver.find_elements(By.CSS_SELECTOR, ".scholarship-item, .scholarship-card, .result-item")
            
            for elem in scholarship_elements[:max_results]:
                try:
                    item = self._parse_scholarship_element(elem)
                    if item:
                        items.append(item)
                except Exception as e:
                    self.log_error("Error parsing scholarship element", e)
            
        except Exception as e:
            self.log_error(f"Error searching for {search_term}", e)
        
        return items
    
    def _parse_scholarship_element(self, elem) -> ScrapedItem:
        """Parse a scholarship listing element"""
        try:
            # Extract title and link
            title_elem = elem.find_element(By.CSS_SELECTOR, "h2, h3, .title, a")
            title = clean_text(title_elem.text)
            url = title_elem.get_attribute('href') if title_elem.tag_name == 'a' else \
                  elem.find_element(By.TAG_NAME, 'a').get_attribute('href')
            
            # Extract description
            try:
                desc_elem = elem.find_element(By.CSS_SELECTOR, ".description, .excerpt, p")
                description = clean_text(desc_elem.text)
            except:
                description = None
            
            # Extract deadline
            try:
                deadline_elem = elem.find_element(By.CSS_SELECTOR, ".deadline, .due-date, .date")
                deadline = parse_date(clean_text(deadline_elem.text))
            except:
                deadline = None
            
            # Extract amount
            try:
                amount_elem = elem.find_element(By.CSS_SELECTOR, ".amount, .value, .award")
                amount = clean_text(amount_elem.text)
            except:
                amount = None
            
            item = ScrapedItem(
                title=title,
                url=url,
                source="scholarships_com",
                description=description,
                posted_date=deadline,
                metadata={
                    "deadline": deadline,
                    "amount": amount,
                    "type": "scholarship"
                }
            )
            
            return item
            
        except Exception as e:
            self.log_error("Error parsing scholarship", e)
            return None
