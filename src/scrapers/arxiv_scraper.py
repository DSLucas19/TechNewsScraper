import arxiv
from typing import List
from datetime import datetime
from src.scrapers.base_scraper import BaseScraper
from src.models import ScrapedItem
from src.utils import clean_text

class ArxivScraper(BaseScraper):
    """Scraper for ArXiv using official API"""
    
    def __init__(self):
        super().__init__("arxiv")
    
    def scrape(self) -> List[ScrapedItem]:
        """
        Scrape papers from ArXiv using the official API
        
        Returns:
            List of ScrapedItem objects
        """
        categories = self.config.get('categories', ['cs.AI', 'cs.LG'])
        max_results_per_category = self.config.get('max_results_per_category', 30)
        sort_by = self.config.get('sort_by', 'submittedDate')
        
        all_items = []
        
        for category in categories:
            try:
                self.log_progress(f"Scraping ArXiv category: {category}...")
                
                # Build search query
                search = arxiv.Search(
                    query=f"cat:{category}",
                    max_results=max_results_per_category,
                    sort_by=arxiv.SortCriterion.SubmittedDate,
                    sort_order=arxiv.SortOrder.Descending
                )
                
                for paper in search.results():
                    item = self._parse_paper(paper, category)
                    if item:
                        all_items.append(item)
                
                self.log_progress(f"Scraped {len(all_items)} papers from {category}")
                
            except Exception as e:
                self.log_error(f"Error scraping ArXiv category {category}", e)
        
        self.log_progress(f"Total papers scraped: {len(all_items)}")
        return all_items
    
    def _parse_paper(self, paper, category: str) -> ScrapedItem:
        """
        Parse an ArXiv paper into a ScrapedItem
        
        Args:
            paper: ArXiv paper result object
            category: ArXiv category
        
        Returns:
            ScrapedItem object
        """
        try:
            # Get authors as comma-separated string
            authors = ", ".join([author.name for author in paper.authors])
            
            # Get categories
            categories_list = [cat for cat in paper.categories]
            
            # Format date
            posted_date = paper.published.strftime("%Y-%m-%d")
            
            item = ScrapedItem(
                title=clean_text(paper.title),
                url=paper.entry_id,
                source="arxiv",
                description=clean_text(paper.summary[:500]),  # First 500 chars
                content=clean_text(paper.summary),
                posted_date=posted_date,
                metadata={
                    "authors": authors,
                    "categories": categories_list,
                    "primary_category": paper.primary_category,
                    "pdf_url": paper.pdf_url,
                    "updated": paper.updated.strftime("%Y-%m-%d"),
                    "comment": paper.comment,
                    "journal_ref": paper.journal_ref
                }
            )
            
            return item
            
        except Exception as e:
            self.log_error(f"Error parsing ArXiv paper", e)
            return None
