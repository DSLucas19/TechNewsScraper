"""
Script to create sample news data for testing the web UI
"""
import json
from pathlib import Path
from datetime import datetime, timedelta

def create_sample_data():
    """Create sample scraped data for testing"""
    
    # Create data directory for today
    today = datetime.now().strftime("%Y-%m-%d")
    date_dir = Path("data") / today
    date_dir.mkdir(parents=True, exist_ok=True)
    
    # Sample news items
    sample_items = [
        {
            "title": "New AI Breakthrough in Machine Learning - Transformer Architecture 2.0",
            "url": "https://reddit.com/r/MachineLearning/comments/sample1",
            "source": "reddit",
            "description": "Researchers have developed a new approach to neural network training that reduces compute requirements by 40% while improving accuracy.",
            "posted_date": "2026-01-12",
            "scraped_date": datetime.now().strftime("%Y-%m-%dT%H:%M:%S"),
            "keywords_matched": ["AI", "machine learning", "neural network", "transformer"],
            "categories": ["research", "AI", "deep learning"],
            "metadata": {"upvotes": 1250, "comments": 89}
        },
        {
            "title": "Full Scholarship for Computer Science Students - $50,000",
            "url": "https://scholarships.com/cs-ai-scholarship-2026",
            "source": "scholarships_com",
            "description": "Amazing opportunity for CS students interested in AI and data science. Full tuition coverage plus living expenses. Deadline: March 31, 2026.",
            "posted_date": "2026-01-10",
            "scraped_date": datetime.now().strftime("%Y-%m-%dT%H:%M:%S"),
            "keywords_matched": ["scholarship", "computer science", "AI", "data science"],
            "categories": ["scholarship", "education"],
            "metadata": {"amount": "$50,000", "deadline": "2026-03-31"}
        },
        {
            "title": "Understanding Diffusion Models: A Comprehensive Guide",
            "url": "https://arxiv.org/abs/2401.12345",
            "source": "arxiv",
            "description": "This paper presents a comprehensive survey of diffusion models for image generation, including recent advances and practical applications.",
            "posted_date": "2026-01-11",
            "scraped_date": datetime.now().strftime("%Y-%m-%dT%H:%M:%S"),
            "keywords_matched": ["diffusion", "image generation", "AI"],
            "categories": ["research", "computer vision", "generative AI"],
            "metadata": {"authors": ["Smith, J.", "Doe, A."], "arxiv_id": "2401.12345"}
        },
        {
            "title": "Data Science Competition: Predict Climate Change Impact - $100,000 Prize",
            "url": "https://kaggle.com/competitions/climate-prediction-2026",
            "source": "fintech_news",
            "description": "International competition challenging data scientists to build models predicting climate change impacts on global economies.",
            "posted_date": "2026-01-09",
            "scraped_date": (datetime.now() - timedelta(days=1)).strftime("%Y-%m-%dT%H:%M:%S"),
            "keywords_matched": ["data science", "competition", "machine learning"],
            "categories": ["competition", "data science"],
            "metadata": {"prize": "$100,000", "deadline": "2026-06-30"}
        },
        {
            "title": "Introduction to Large Language Models Course - Free Online",
            "url": "https://hannahed.co/courses/llm-foundations",
            "source": "hannahed",
            "description": "Free comprehensive course covering the fundamentals of LLMs, including architecture, training, and fine-tuning techniques.",
            "posted_date": "2026-01-08",
            "scraped_date": (datetime.now() - timedelta(days=2)).strftime("%Y-%m-%dT%H:%M:%S"),
            "keywords_matched": ["LLM", "AI", "course", "machine learning"],
            "categories": ["education", "AI", "online course"],
            "metadata": {"duration": "6 weeks", "level": "intermediate"}
        },
        {
            "title": "Học bổng toàn phần du học Mỹ ngành Công nghệ thông tin",
            "url": "https://vietgenius.vn/hoc-bong-my-cntt-2026",
            "source": "vietgenius_vn",
            "description": "Cơ hội học bổng 100% học phí và sinh hoạt phí cho sinh viên Việt Nam muốn theo học ngành CNTT tại Mỹ.",
            "posted_date": "2026-01-11",
            "scraped_date": datetime.now().strftime("%Y-%m-%dT%H:%M:%S"),
            "keywords_matched": ["scholarship", "IT", "computer science"],
            "categories": ["scholarship", "international", "IT"],
            "metadata": {"country": "USA", "deadline": "2026-04-15"}
        },
        {
            "title": "Natural Language Processing with Transformers - Latest Research",
            "url": "https://reddit.com/r/learnmachinelearning/comments/nlp-transformers",
            "source": "reddit",
            "description": "Discussion on the latest advancements in NLP using transformer architectures, including GPT-4 and beyond.",
            "posted_date": "2026-01-13",
            "scraped_date": datetime.now().strftime("%Y-%m-%dT%H:%M:%S"),
            "keywords_matched": ["NLP", "transformers", "GPT", "machine learning"],
            "categories": ["research", "NLP", "AI"],
            "metadata": {"upvotes": 856, "comments": 142}
        },
        {
            "title": "Google AI Research Internship 2026 - Apply Now",
            "url": "https://youth.com.vn/google-ai-internship-2026",
            "source": "youth_com_vn",
            "description": "Google is offering AI research internships for undergraduate and graduate students. Applications open until February 28, 2026.",
            "posted_date": "2026-01-12",
            "scraped_date": datetime.now().strftime("%Y-%m-%dT%H:%M:%S"),
            "keywords_matched": ["internship", "AI", "Google", "research"],
            "categories": ["internship", "opportunity", "AI"],
            "metadata": {"company": "Google", "deadline": "2026-02-28"}
        }
    ]
    
    # Group by source and create separate files
    by_source = {}
    for item in sample_items:
        source = item["source"]
        if source not in by_source:
            by_source[source] = []
        by_source[source].append(item)
    
    # Save individual source files
    for source, items in by_source.items():
        data = {
            "scrape_metadata": {
                "date": today,
                "source": source,
                "total_items": len(items),
                "execution_time_seconds": 2.5
            },
            "items": items
        }
        
        output_file = date_dir / f"{source}.json"
        with open(output_file, 'w', encoding='utf-8') as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
        
        print(f"✅ Created {output_file} with {len(items)} items")
    
    # Create combined summary file
    summary = {
        "generated_at": datetime.now().strftime("%Y-%m-%dT%H:%M:%S"),
        "total_items": len(sample_items),
        "sources": {source: len(items) for source, items in by_source.items()},
        "items_by_source": {source: items for source, items in by_source.items()},
        "all_items": sample_items
    }
    
    summary_file = date_dir / "all_results.json"
    with open(summary_file, 'w', encoding='utf-8') as f:
        json.dump(summary, f, ensure_ascii=False, indent=2)
    
    print(f"✅ Created {summary_file} with {len(sample_items)} total items")
    print(f"\n📊 Summary:")
    print(f"   Total items: {len(sample_items)}")
    print(f"   Sources: {len(by_source)}")
    print(f"   Date: {today}")

if __name__ == "__main__":
    create_sample_data()
