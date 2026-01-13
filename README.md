# AI News Scraper 🤖📰

A powerful, AI-enhanced web scraper that automatically collects scholarships, competitions, and news related to Data Science, AI, ML, and IT from 8+ sources. Features an intelligent dashboard with AI-powered summaries and insights.

![Python](https://img.shields.io/badge/python-3.8+-blue.svg)
![License](https://img.shields.io/badge/license-MIT-green.svg)
![AI](https://img.shields.io/badge/AI-Gemma%203-purple.svg)

## ✨ Key Features

### 🎯 Multi-Source Scraping
- **8 Integrated Sources**: Reddit, ArXiv, Fintech News, Scholarships.com, YBOX.vn, Vietgenius.vn, Youth.com.vn, HannahEd
- **Smart Filtering**: Keyword-based matching in English & Vietnamese
- **Auto-Deduplication**: Prevents duplicate entries across scraping sessions

### 🤖 AI-Powered Intelligence
- **Individual Summaries**: Click any article for an AI-generated summary (Markdown & LaTeX supported)
- **Dashboard Overview**: Automatic analysis of all visible news with key themes and insights
- **Smart Caching**: Summaries are cached for instant loading
- **Vietnamese Output**: AI summaries in Vietnamese for local context

### 🎨 Modern Web Dashboard
- **Real-time Statistics**: Track total items, sources, and categories
- **Advanced Filtering**: Filter by source, category, and date range (7/14/30/90 days)
- **Instant Search**: Search across titles, descriptions, and keywords
- **Beautiful UI**: Dark mode with glassmorphism effects and smooth animations
- **Responsive Design**: Works on desktop and mobile

### 💾 Robust Data Management
- **SQLite Database**: Efficient storage and querying
- **JSON Fallback**: Alternative file-based storage
- **Session Tracking**: Complete history of all scraping runs
- **Statistics API**: Comprehensive analytics endpoints

## 🚀 Quick Start

### Prerequisites
- Python 3.8+
- Google Chrome (for Selenium scrapers)
- Google AI API Key (for summarization features)

### Installation

1. **Clone the repository**
```bash
git clone https://github.com/yourusername/ai-news-scraper.git
cd ai-news-scraper
```

2. **Install dependencies**
```bash
pip install -r requirements.txt
```

3. **Configure API Keys**

Create a `.env` file in the project root:
```env
# Google AI (Gemini/Gemma) - Required for Summarization
GOOGLE_API_KEY=your_google_api_key_here

# Reddit API (Optional - only if you enable Reddit scraper)
REDDIT_CLIENT_ID=your_reddit_client_id
REDDIT_CLIENT_SECRET=your_reddit_client_secret
REDDIT_USER_AGENT=ScholarshipScraper/1.0
```

**Get your Google AI API key**: https://aistudio.google.com/app/apikey

4. **Run the scraper**
```bash
python main.py
```

5. **Start the dashboard**
```bash
python server.py
```

6. **Open your browser**
Navigate to [http://localhost:8080](http://localhost:8080)

## 📖 Usage

### Scraping News

**Run all enabled scrapers:**
```bash
python main.py
```

**Run a specific scraper:**
```bash
python main.py arxiv        # Research papers
python main.py fintech      # Fintech news
python main.py ybox         # Vietnamese scholarships
```

### Configuration

**Enable/Disable Sources** - Edit `config/scraper_config.json`:
```json
{
  "reddit": {
    "enabled": false  # Set to true to enable
  }
}
```

**Customize Keywords** - Edit `config/keywords.json`:
```json
{
  "your_category": {
    "en": ["keyword1", "keyword2"],
    "vi": ["từ khóa 1", "từ khóa 2"]
  }
}
```

## 🎥 Screenshots

### Dashboard with AI Overview
![Dashboard](docs/dashboard_screenshot.png)
*AI-powered overview analyzes all visible news and highlights key themes*

### Individual Article Summary
![Summary Modal](docs/summary_modal.png)
*Click any article for instant AI summary with Markdown formatting*

## 🏗️ Project Structure

```
ai-news-scraper/
├── src/
│   ├── scrapers/          # Individual source scrapers
│   ├── models.py          # Data models
│   ├── database.py        # SQLite database manager
│   └── data_manager.py    # JSON file manager
├── config/
│   ├── scraper_config.json
│   ├── keywords.json
│   └── settings.py
├── templates/
│   └── index.html         # Dashboard UI
├── data/                  # Scraped data storage
├── logs/                  # Application logs
├── server.py             # Flask web server
├── main.py               # Scraper entry point
└── requirements.txt
```

## 🔧 API Endpoints

### `GET /api/news`
Fetch filtered news items
- **Query Params**: `source`, `category`, `days_back`

### `GET /api/statistics`
Get dashboard statistics

### `POST /api/summarize`
Generate AI summary for a single article
- **Body**: `{title, description, content}`

### `POST /api/overview`
Generate AI overview for multiple articles
- **Body**: `{items: [...]}`

## 🤝 Contributing

Contributions are welcome! Please feel free to submit a Pull Request.

## 📝 License

This project is licensed under the MIT License.

## ⚠️ Legal Notice

This scraper implements rate limiting and respectful delays. Always check each website's `robots.txt` and Terms of Service before scraping. Use APIs (Reddit, ArXiv) where available.

## 🙏 Acknowledgments

- **Google Gemma 3** for AI summarization
- **KaTeX** for LaTeX math rendering
- **Marked.js** for Markdown parsing
- All the data sources for providing valuable information

---

Made with ❤️ for the data science and scholarship community
