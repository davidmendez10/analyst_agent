# AI Startup News Analyst Agent

[![Python 3.8+](https://img.shields.io/badge/python-3.8+-blue.svg)](https://www.python.org/downloads/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)

An intelligent pipeline that automatically fetches, processes, and analyzes AI startup news from Google News RSS feeds using LLM-powered structured data extraction.

## 🌟 Features

- **Automated News Fetching** - Pulls real-time AI startup news from Google News RSS feeds
- **Smart Deduplication** - Multi-strategy duplicate detection (URL, title similarity, summary similarity, event-level matching)
- **Quality Filtering** - Removes low-quality stub articles automatically
- **LLM-Powered Extraction** - Uses Groq's Llama 3.1 8B model to extract:
  - Company names
  - Article categories (13+ categories: robotics, health AI, fintech, etc.)
  - Sentiment scores (-1 to 1)
  - Funding event detection
- **Robust Error Handling** - Retry logic with exponential backoff, fallback heuristics
- **Multiple Output Formats** - JSON and CSV exports
- **Comprehensive Logging** - Detailed execution tracking

## 📋 Prerequisites

- Python 3.8 or higher
- pip (Python package installer)
- Groq API key (free tier available at [console.groq.com](https://console.groq.com))

## 🚀 Installation

### Step 1: Clone the Repository

```bash
git clone https://github.com/davidmendez10/analyst_agent.git
cd analyst_agent
```

### Step 2: Create Virtual Environment

**On Windows (PowerShell):**
```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
```

**On Windows (CMD):**
```cmd
python -m venv venv
venv\Scripts\activate.bat
```

**On macOS/Linux:**
```bash
python3 -m venv venv
source venv/bin/activate
```

You should see `(venv)` prefix in your terminal after activation.

### Step 3: Install Dependencies

```bash
pip install -r requirements.txt
```

This will install:
- `feedparser>=6.0.10` - RSS feed parsing
- `groq>=0.9.0` - Groq API client for LLM
- `python-dotenv>=1.0.0` - Environment variable management

### Step 4: Set Up Environment Variables

1. Create a `.env` file in the project root:

```bash
# On Windows PowerShell
New-Item .env

# On macOS/Linux
touch .env
```

2. Add your Groq API key to `.env`:

```env
GROQ_API_KEY=your-groq-api-key-here
```

**Get your free API key:** [https://console.groq.com](https://console.groq.com)

## 📦 Project Structure

```
analyst_agent/
├── fetch_news.py           # RSS feed fetching and HTML cleaning
├── process_articles.py     # Deduplication and quality filtering
├── llm_extract.py          # LLM-powered structured data extraction
├── utils.py                # JSON/CSV I/O and summary statistics
├── run_pipeline.py         # Main orchestration script
├── requirements.txt        # Python dependencies
├── .env                    # Environment variables (create this)
├── .env.example            # Example environment file
└── README.md               # This file
```

## 🎯 Quick Start

### Basic Usage

Run the complete pipeline:

```bash
python run_pipeline.py
```

This will:
1. Fetch latest AI startup news from Google News
2. Remove duplicates and low-quality articles
3. Extract structured data using Groq LLM
4. Save results to `output.json` and `output.csv`
5. Print summary statistics

### Command Line Options

```bash
# Specify custom output files
python run_pipeline.py --output-json my_results.json --output-csv my_results.csv

# Run without LLM extraction (faster, uses heuristics only)
python run_pipeline.py --no-llm

# View help
python run_pipeline.py --help
```

## 📊 Output Files

### output.json
```json
[
  {
    "title": "Anthropic Raises $500M in Series C",
    "link": "https://example.com/article",
    "summary": "AI safety company...",
    "published": "2025-11-21",
    "source": "TechCrunch",
    "company_name": "Anthropic",
    "category": "nlp",
    "sentiment_score": 0.8,
    "is_funding_news": true
  }
]
```

### output.csv
Spreadsheet-friendly format with columns:
- title, link, summary, published, source
- company_name, category, sentiment_score, is_funding_news

## ⚙️ Configuration

### Change RSS Feed Query

Edit `fetch_news.py`:
```python
RSS_URL = "https://news.google.com/rss/search?q=YOUR_QUERY&hl=en-US&gl=US&ceid=US:en"
```

### Adjust Deduplication Thresholds

Edit `process_articles.py`:
```python
# Title similarity threshold (default: 0.70)
if title_sim > 0.70:
    is_duplicate = True

# Summary similarity threshold (default: 0.60)
if summary_sim > 0.60:
    is_duplicate = True
```

### Modify Quality Filter

Edit `process_articles.py`:
```python
# Minimum summary length (default: 120 characters)
filtered = hype_filter(articles, min_summary_length=120)
```

### Add Custom Categories

Edit `llm_extract.py`:
```python
CATEGORIES = {
    'your_category': ['keyword1', 'keyword2', 'keyword3'],
    # ... existing categories
}
```

## 🔄 Pipeline Stages

### Stage 1: Data Acquisition
- Fetches articles from Google News RSS feed
- Cleans HTML and extracts metadata
- **Output:** 50-100 raw articles

### Stage 2: Data Cleaning
- **Deduplication:** Removes exact URLs, similar titles (>70%), similar summaries (>60%), event duplicates
- **Quality Filter:** Removes articles with summary < 120 characters
- **Output:** 20-40 filtered unique articles

### Stage 3: AI Extraction
- Baseline heuristics (category + sentiment)
- LLM extraction via Groq API (3 retries, exponential backoff)
- Merge results with fallback to heuristics
- **Output:** 20-40 enriched articles with structured data

### Stage 4: Data Export
- Save to JSON (pretty-printed, UTF-8)
- Save to CSV (spreadsheet-compatible)
- Print summary statistics

## 🐛 Troubleshooting

### Error: "GROQ_API_KEY not set"

**Solution:**
1. Check `.env` file exists in project root
2. Verify API key is correct: `GROQ_API_KEY=gsk_...`
3. Restart terminal and reactivate virtual environment

### Error: "No module named 'groq'"

**Solution:**
```bash
pip install -r requirements.txt
```

### Empty output.json / output.csv

**Possible causes:**
1. No internet connection
2. Google News RSS feed temporarily unavailable
3. All articles were filtered out (too short summaries)

**Check logs for details**

### Virtual Environment Not Activating

**Windows PowerShell - Execution Policy Error:**
```powershell
Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser
.\venv\Scripts\Activate.ps1
```

## 📈 Performance

- **Fetching:** 2-5 seconds
- **Processing:** <1 second
- **LLM Extraction:** 20-40 seconds (depends on article count)
- **Total:** ~25-45 seconds for typical run

## 🔐 API Rate Limits

**Groq Free Tier:**
- 30 requests per minute
- Pipeline includes 0.5s delay between requests
- Automatic retry with exponential backoff

## 🛠️ Development

### Testing Individual Modules

```bash
# Test news fetching
python fetch_news.py

# Test article processing
python process_articles.py

# Test LLM extraction
python llm_extract.py

# Test utilities
python utils.py
```

### Adding New Features

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Test thoroughly
5. Submit a pull request

## 📝 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## 🤝 Contributing

Contributions are welcome! Please feel free to submit a Pull Request.

## 📧 Contact

**Project Repository:** [https://github.com/davidmendez10/analyst_agent](https://github.com/davidmendez10/analyst_agent)

**Issues:** [https://github.com/davidmendez10/analyst_agent/issues](https://github.com/davidmendez10/analyst_agent/issues)

## 🙏 Acknowledgments

- Google News RSS for data source
- Groq for LLM API
- feedparser library for RSS parsing

---

**Made with ❤️ for AI startup research**
