from selenium.webdriver.common.by import By
from typing import List
from src.scrapers.base_scraper import BaseScraper
from src.models import ScrapedItem
from src.utils import get_webdriver, clean_text, delay, parse_date

class YboxScraper(BaseScraper):
    """Scraper for YBOX.vn (Vietnamese scholarship site)"""
    
    def __init__(self):
        super().__init__("ybox_vn")
        self.driver = None
    
    def scrape(self) -> List[ScrapedItem]:
        """
        Scrape scholarship listings from YBOX.vn
        
        Returns:
            List of ScrapedItem objects
        """
        try:
            self.driver = get_webdriver()
            base_url = self.config.get('base_url', 'https://ybox.vn/hoc-bong')
            max_pages = self.config.get('max_pages', 10)
            
            all_items = []
            
            for page in range(1, max_pages + 1):
                self.log_progress(f"Scraping YBOX.vn page {page}")
                
                url = f"{base_url}?page={page}" if page > 1 else base_url
                self.driver.get(url)
                delay(3)
                
                items = self._extract_scholarships()
                all_items.extend(items)
                
                self.log_progress(f"Found {len(items)} items on page {page}")
                delay(self.config.get('delay_between_requests', 3))
            
            self.log_progress(f"Total items scraped: {len(all_items)}")
            return all_items
            
        except Exception as e:
            self.log_error("Error in YBOX scraper", e)
            return []
        finally:
            if self.driver:
                self.driver.quit()
    
    def _extract_scholarships(self) -> List[ScrapedItem]:
        """Extract scholarship listings from current page"""
        items = []
        
        try:
            # Adjust selectors based on actual YBOX.vn structure
            scholarship_elements = self.driver.find_elements(
                By.CSS_SELECTOR, 
                ".scholarship-item, .post-item, .card, article"
            )
            
            for elem in scholarship_elements:
                try:
                    item = self._parse_ybox_element(elem)
                    if item:
                        items.append(item)
                except Exception as e:
                    self.log_error("Error parsing element", e)
                    
        except Exception as e:
            self.log_error("Error extracting scholarships", e)
        
        return items
    
    def _parse_ybox_element(self, elem) -> ScrapedItem:
        """Parse a YBOX scholarship element"""
        try:
            # Title and link
            title_elem = elem.find_element(By.CSS_SELECTOR, "h2, h3, .title, a.title")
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
            
            # Deadline/Date
            try:
                date_elem = elem.find_element(By.CSS_SELECTOR, ".date, .deadline, .time")
                date_text = clean_text(date_elem.text)
                posted_date = parse_date(date_text)
            except:
                posted_date = None
            
            # Category/Tags
            try:
                category_elem = elem.find_element(By.CSS_SELECTOR, ".category, .tag, .label")
                category = clean_text(category_elem.text)
            except:
                category = None
            
            item = ScrapedItem(
                title=title,
                url=url,
                source="ybox_vn",
                description=description,
                posted_date=posted_date,
                metadata={
                    "category": category,
                    "language": "vi",
                    "region": "Vietnam"
                }
            )
            
            return item
            
        except Exception as e:
            self.log_error("Error parsing YBOX element", e)
            return None
