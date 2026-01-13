from selenium.webdriver.common.by import By
from typing import List
from src.scrapers.base_scraper import BaseScraper
from src.models import ScrapedItem
from src.utils import get_webdriver, clean_text, delay, parse_date

class HannahedScraper(BaseScraper):
    """Scraper for HannahEd.co"""
    
    def __init__(self):
        super().__init__("hannahed")
        self.driver = None
    
    def scrape(self) -> List[ScrapedItem]:
        """
        Scrape scholarship listings from HannahEd.co
        
        Returns:
            List of ScrapedItem objects
        """
        try:
            self.driver = get_webdriver()
            base_url = self.config.get('base_url', 'https://hannahed.co/scholarships')
            max_items = self.config.get('max_items', 100)
            
            self.log_progress(f"Scraping HannahEd.co...")
            self.driver.get(base_url)
            delay(4)  # Wait for page to load
            
            # Scroll to load more items (if infinite scroll)
            self._scroll_to_load_more()
            
            items = self._extract_scholarships(max_items)
            
            self.log_progress(f"Total scholarships scraped: {len(items)}")
            return items
            
        except Exception as e:
            self.log_error("Error in HannahEd scraper", e)
            return []
        finally:
            if self.driver:
                self.driver.quit()
    
    def _scroll_to_load_more(self, max_scrolls: int = 5):
        """Scroll page to trigger loading more content"""
        try:
            for i in range(max_scrolls):
                self.driver.execute_script("window.scrollTo(0, document.body.scrollHeight);")
                delay(2)
                self.log_progress(f"Scrolled {i+1}/{max_scrolls} times")
        except Exception as e:
            self.log_error("Error scrolling page", e)
    
    def _extract_scholarships(self, max_items: int) -> List[ScrapedItem]:
        """Extract scholarship listings from page"""
        items = []
        
        try:
            # Adjust selectors based on actual HannahEd.co structure
            scholarship_elements = self.driver.find_elements(
                By.CSS_SELECTOR,
                ".scholarship-card, .scholarship-item, .card, article, .listing-item"
            )
            
            for elem in scholarship_elements[:max_items]:
                try:
                    item = self._parse_hannahed_element(elem)
                    if item:
                        items.append(item)
                except Exception as e:
                    self.log_error("Error parsing element", e)
                    
        except Exception as e:
            self.log_error("Error extracting scholarships", e)
        
        return items
    
    def _parse_hannahed_element(self, elem) -> ScrapedItem:
        """Parse a HannahEd scholarship element"""
        try:
            # Title and link
            title_elem = elem.find_element(By.CSS_SELECTOR, "h2, h3, .title, .scholarship-name")
            title = clean_text(title_elem.text)
            
            # Get URL
            try:
                link_elem = title_elem if title_elem.tag_name == 'a' else elem.find_element(By.TAG_NAME, 'a')
                url = link_elem.get_attribute('href')
            except:
                url = self.driver.current_url
            
            # Description
            try:
                desc_elem = elem.find_element(By.CSS_SELECTOR, ".description, .excerpt, .summary, p")
                description = clean_text(desc_elem.text)
            except:
                description = None
            
            # Deadline
            try:
                deadline_elem = elem.find_element(By.CSS_SELECTOR, ".deadline, .due-date, .date, .closing-date")
                deadline_text = clean_text(deadline_elem.text)
                posted_date = parse_date(deadline_text)
            except:
                posted_date = None
            
            # Amount
            try:
                amount_elem = elem.find_element(By.CSS_SELECTOR, ".amount, .value, .award, .prize")
                amount = clean_text(amount_elem.text)
            except:
                amount = None
            
            # Eligibility
            try:
                eligibility_elem = elem.find_element(By.CSS_SELECTOR, ".eligibility, .requirements, .criteria")
                eligibility = clean_text(eligibility_elem.text)
            except:
                eligibility = None
            
            item = ScrapedItem(
                title=title,
                url=url,
                source="hannahed",
                description=description,
                posted_date=posted_date,
                metadata={
                    "deadline": posted_date,
                    "amount": amount,
                    "eligibility": eligibility,
                    "type": "scholarship"
                }
            )
            
            return item
            
        except Exception as e:
            self.log_error("Error parsing HannahEd element", e)
            return None
