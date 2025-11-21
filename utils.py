import json
import csv
from typing import List, Dict
from pathlib import Path
import logging

logger = logging.getLogger(__name__)

def save_to_json(articles: List[Dict], filepath: str = "output.json") -> None:
    try:
        with open(filepath, 'w', encoding='utf-8') as f:
            json.dump(articles, f, ensure_ascii=False, indent=2)
        logger.info(f"Saved {len(articles)} articles to {filepath}")
    except Exception as e:
        logger.error(f"Error saving to JSON: {e}")

def save_to_csv(articles: List[Dict], filepath: str = "output.csv", mode: str = 'w') -> None:
    if not articles:
        logger.warning("No articles to save to CSV")
        return
    
    try:
        fieldnames = list(articles[0].keys())
        file_exists = Path(filepath).exists()
        write_header = mode == 'w' or not file_exists
        
        with open(filepath, mode, encoding='utf-8', newline='') as f:
            writer = csv.DictWriter(f, fieldnames=fieldnames)
            
            if write_header:
                writer.writeheader()
            
            writer.writerows(articles)
        
        logger.info(f"Saved {len(articles)} articles to {filepath} (mode={mode})")
    except Exception as e:
        logger.error(f"Error saving to CSV: {e}")

def load_from_json(filepath: str) -> List[Dict]:
    try:
        with open(filepath, 'r', encoding='utf-8') as f:
            articles = json.load(f)
        logger.info(f"Loaded {len(articles)} articles from {filepath}")
        return articles
    except FileNotFoundError:
        logger.warning(f"File not found: {filepath}")
        return []
    except Exception as e:
        logger.error(f"Error loading from JSON: {e}")
        return []

def print_summary(articles: List[Dict]) -> None:
    if not articles:
        print("No articles to summarize")
        return
    
    print(f"\n{'='*60}")
    print(f"ARTICLES SUMMARY")
    print(f"{'='*60}")
    print(f"Total articles: {len(articles)}")
    
    if 'category' in articles[0]:
        categories = {}
        for article in articles:
            cat = article.get('category', 'unknown')
            categories[cat] = categories.get(cat, 0) + 1
        
        print(f"\nBy Category:")
        for cat, count in sorted(categories.items(), key=lambda x: x[1], reverse=True):
            print(f"  {cat}: {count}")
    
    if 'is_funding_news' in articles[0]:
        funding_count = sum(1 for a in articles if a.get('is_funding_news', False))
        print(f"\nFunding news: {funding_count}/{len(articles)}")
    
    if 'sentiment_score' in articles[0]:
        sentiments = [a.get('sentiment_score', 0) for a in articles]
        avg_sentiment = sum(sentiments) / len(sentiments) if sentiments else 0
        print(f"Average sentiment: {avg_sentiment:.2f}")
    
    if 'source' in articles[0]:
        sources = {}
        for article in articles:
            src = article.get('source', 'Unknown')
            sources[src] = sources.get(src, 0) + 1
        
        print(f"\nTop Sources:")
        for src, count in sorted(sources.items(), key=lambda x: x[1], reverse=True)[:5]:
            print(f"  {src}: {count}")
    
    print(f"{'='*60}\n")

if __name__ == "__main__":
    test_articles = [
        {
            'title': 'Test Article 1',
            'link': 'https://example.com/1',
            'summary': 'Test summary 1',
            'source': 'TechCrunch',
            'category': 'nlp',
            'sentiment_score': 0.8,
            'is_funding_news': True
        },
        {
            'title': 'Test Article 2',
            'link': 'https://example.com/2',
            'summary': 'Test summary 2',
            'source': 'VentureBeat',
            'category': 'robotics',
            'sentiment_score': 0.5,
            'is_funding_news': False
        }
    ]
    
    save_to_json(test_articles, 'test_output.json')
    save_to_csv(test_articles, 'test_output.csv')
    
    loaded = load_from_json('test_output.json')
    print_summary(loaded)
