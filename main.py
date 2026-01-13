#!/usr/bin/env python
"""
Web Scraper Bot - Main Entry Point
Scrapes scholarships, competitions, and data science news from multiple sources
"""

import sys
import logging
from datetime import datetime
from pathlib import Path
import time

# Add src to path
sys.path.insert(0, str(Path(__file__).parent))

from src.utils import setup_logging
from src.data_manager import DataManager
from src.models import ScrapeMetadata
from config.settings import LOG_FILE, LOG_LEVEL

# Import all scrapers
from src.scrapers.reddit_scraper import RedditScraper
from src.scrapers.arxiv_scraper import ArxivScraper
from src.scrapers.fintech_scraper import FintechScraper
from src.scrapers.scholarships_scraper import ScholarshipsScraper
from src.scrapers.ybox_scraper import YboxScraper
from src.scrapers.vietnamese_scrapers import VietgeniusScraper, YouthScraper
from src.scrapers.hannahed_scraper import HannahedScraper


def run_all_scrapers():
    """Execute all enabled scrapers and save results"""
    
    # Setup logging
    logger = setup_logging("main", log_file=LOG_FILE)
    logger.info("=" * 60)
    logger.info("Starting Web Scraper Bot")
    logger.info(f"Run started at: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    logger.info("=" * 60)
    
    # Initialize data manager
    data_manager = DataManager()
    
    # Initialize all scrapers
    scrapers = [
        RedditScraper(),
        ArxivScraper(),
        FintechScraper(),
        ScholarshipsScraper(),
        YboxScraper(),
        VietgeniusScraper(),
        YouthScraper(),
        HannahedScraper()
    ]
    
    all_results = []
    scraper_stats = {}
    
    # Run each enabled scraper
    for scraper in scrapers:
        if not scraper.is_enabled():
            logger.info(f"Skipping {scraper.name} (disabled in config)")
            continue
        
        try:
            logger.info(f"\n{'='*50}")
            logger.info(f"Running {scraper.name}...")
            logger.info(f"{'='*50}")
            
            start_time = time.time()
            
            # Scrape data
            results = scraper.scrape()
            
            # Filter by keywords
            filtered = scraper.filter_by_keywords(results)
            
            execution_time = round(time.time() - start_time, 2)
            
            # Create metadata
            metadata = ScrapeMetadata(
                date=datetime.now().strftime("%Y-%m-%d"),
                source=scraper.name,
                total_items=len(filtered),
                execution_time_seconds=execution_time
            )
            
            # Save to JSON
            output_file = data_manager.save_to_json(filtered, scraper.name, metadata)
            
            all_results.extend(filtered)
            scraper_stats[scraper.name] = {
                "total": len(filtered),
                "time": execution_time,
                "file": str(output_file)
            }
            
            logger.info(f"✓ Completed {scraper.name}: {len(filtered)} relevant items found")
            logger.info(f"  Execution time: {execution_time}s")
            logger.info(f"  Saved to: {output_file}")
            
        except Exception as e:
            logger.error(f"✗ Error in {scraper.name}: {e}", exc_info=True)
            scraper_stats[scraper.name] = {
                "total": 0,
                "time": 0,
                "error": str(e)
            }
    
    # Create summary
    if all_results:
        logger.info(f"\n{'='*50}")
        logger.info("Creating summary...")
        logger.info(f"{'='*50}")
        
        summary_file = data_manager.create_summary(all_results)
        stats = data_manager.get_statistics(all_results)
        
        logger.info(f"Summary saved to: {summary_file}")
        logger.info(f"\n📊 FINAL STATISTICS:")
        logger.info(f"  Total items scraped: {stats['total_items']}")
        logger.info(f"  Average relevance score: {stats['avg_relevance_score']}")
        logger.info(f"\n  By Source:")
        for source, count in stats['by_source'].items():
            logger.info(f"    - {source}: {count} items")
        logger.info(f"\n  By Category:")
        for category, count in stats['by_category'].items():
            logger.info(f"    - {category}: {count} items")
    else:
        logger.warning("No results collected from any scraper")
    
    logger.info(f"\n{'='*60}")
    logger.info("Web Scraper Bot completed")
    logger.info(f"Run finished at: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    logger.info("=" * 60)


def run_single_scraper(scraper_name: str):
    """Run a single scraper by name"""
    
    scraper_map = {
        "reddit": RedditScraper,
        "arxiv": ArxivScraper,
        "fintech": FintechScraper,
        "scholarships": ScholarshipsScraper,
        "ybox": YboxScraper,
        "vietgenius": VietgeniusScraper,
        "youth": YouthScraper,
        "hannahed": HannahedScraper
    }
    
    if scraper_name not in scraper_map:
        print(f"Error: Unknown scraper '{scraper_name}'")
        print(f"Available scrapers: {', '.join(scraper_map.keys())}")
        return
    
    logger = setup_logging("main", log_file=LOG_FILE)
    logger.info(f"Running single scraper: {scraper_name}")
    
    scraper = scraper_map[scraper_name]()
    data_manager = DataManager()
    
    try:
        results = scraper.scrape()
        filtered = scraper.filter_by_keywords(results)
        
        output_file = data_manager.save_to_json(filtered, scraper.name)
        
        logger.info(f"✓ Completed: {len(filtered)} items saved to {output_file}")
        
    except Exception as e:
        logger.error(f"✗ Error: {e}", exc_info=True)


if __name__ == "__main__":
    if len(sys.argv) > 1:
        # Run specific scraper
        scraper_name = sys.argv[1]
        run_single_scraper(scraper_name)
    else:
        # Run all scrapers
        run_all_scrapers()
