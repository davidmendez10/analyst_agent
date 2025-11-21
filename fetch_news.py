import feedparser
import re
from html import unescape
from typing import List, Dict, Optional
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

RSS_URL = "https://news.google.com/rss/search?q=AI%20startup&hl=en-US&gl=US&ceid=US:en"

def _strip_html(text: Optional[str]) -> str:
    if not text:
        return ""
    clean = re.sub(r"<[^>]+>", " ", text)
    clean = re.sub(r"\s+", " ", clean).strip()
    return unescape(clean)

def _source_from_entry(entry: Dict) -> str:
    try:
        if hasattr(entry, 'source') and isinstance(entry.source, dict):
            src = entry.source.get('title')
            if src:
                return src
    except (AttributeError, TypeError):
        pass
    
    src = (
        entry.get('source', {}).get('title') or
        entry.get('publisher') or
        entry.get('author') or
        'Unknown'
    )
    return src

def fetch_ai_startup_news() -> List[Dict[str, str]]:
    try:
        logger.info(f"Fetching RSS feed from {RSS_URL}")
        feed = feedparser.parse(RSS_URL)
        
        if feed.bozo:
            logger.warning(f"Feed parsing warning: {feed.bozo_exception}")
        
        articles = []
        for entry in feed.entries:
            article = {
                'title': _strip_html(entry.get('title', '')),
                'link': entry.get('link', ''),
                'summary': _strip_html(entry.get('summary', '')),
                'published': entry.get('published', ''),
                'source': _source_from_entry(entry)
            }
            
            if article['title'] and article['link']:
                articles.append(article)
        
        logger.info(f"Fetched {len(articles)} articles")
        return articles
        
    except Exception as e:
        logger.error(f"Error fetching news: {e}")
        return []

if __name__ == "__main__":
    articles = fetch_ai_startup_news()
    for i, article in enumerate(articles[:5], 1):
        print(f"\n{i}. {article['title']}")
        print(f"   Source: {article['source']}")
        print(f"   Link: {article['link']}")
