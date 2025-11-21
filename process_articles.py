import re
from difflib import SequenceMatcher
from typing import List, Dict, Set
import logging

logger = logging.getLogger(__name__)

FUNDING_KEYWORDS = {
    'raises', 'raised', 'funding', 'investment', 'series a', 'series b', 'series c',
    'seed round', 'valuation', 'venture capital', 'investors', 'closes', 'secures',
    'million', 'billion', 'fundraise', 'capital', 'led by', 'backed by'
}

COMPANY_PATTERNS = [
    r'\b([A-Z][a-z]+(?:\s+[A-Z][a-z]+)*)\s+(?:raises|raised|secures|closes)',
    r'\b([A-Z][a-z]+(?:\s+[A-Z][a-z]+)*)\s+(?:AI|startup)',
    r'^([A-Z][a-z]+(?:\s+[A-Z][a-z]+)*)',
]

def normalize_text(text: str) -> str:
    if not text:
        return ""
    normalized = re.sub(r'[^\w\s]', ' ', text.lower())
    normalized = re.sub(r'\s+', ' ', normalized).strip()
    return normalized

def similarity(a: str, b: str) -> float:
    if not a or not b:
        return 0.0
    return SequenceMatcher(None, normalize_text(a), normalize_text(b)).ratio()

def extract_company_name(text: str) -> str:
    for pattern in COMPANY_PATTERNS:
        match = re.search(pattern, text)
        if match:
            return match.group(1)
    return ""

def is_event_duplicate(article1: Dict, article2: Dict) -> bool:
    text1 = f"{article1.get('title', '')} {article1.get('summary', '')}".lower()
    text2 = f"{article2.get('title', '')} {article2.get('summary', '')}".lower()
    
    has_funding1 = any(kw in text1 for kw in FUNDING_KEYWORDS)
    has_funding2 = any(kw in text2 for kw in FUNDING_KEYWORDS)
    
    if has_funding1 and has_funding2:
        company1 = extract_company_name(article1.get('title', ''))
        company2 = extract_company_name(article2.get('title', ''))
        
        if company1 and company2 and similarity(company1, company2) > 0.8:
            return True
    
    return False

def deduplicate_articles(articles: List[Dict]) -> List[Dict]:
    if not articles:
        return []
    
    seen_links: Set[str] = set()
    kept_articles: List[Dict] = []
    
    for article in articles:
        link = article.get('link', '')
        
        if link in seen_links:
            continue
        
        is_duplicate = False
        for kept in kept_articles:
            title_sim = similarity(article.get('title', ''), kept.get('title', ''))
            if title_sim > 0.70:
                logger.debug(f"Duplicate title found (sim={title_sim:.2f})")
                is_duplicate = True
                break
            
            summary_sim = similarity(article.get('summary', ''), kept.get('summary', ''))
            if summary_sim > 0.60:
                logger.debug(f"Duplicate summary found (sim={summary_sim:.2f})")
                is_duplicate = True
                break
            
            if is_event_duplicate(article, kept):
                logger.debug(f"Event duplicate found")
                is_duplicate = True
                break
        
        if not is_duplicate:
            kept_articles.append(article)
            seen_links.add(link)
    
    logger.info(f"Deduplicated: {len(articles)} -> {len(kept_articles)} articles")
    return kept_articles

def hype_filter(articles: List[Dict], min_summary_length: int = 120) -> List[Dict]:
    filtered = [
        article for article in articles
        if len(article.get('summary', '')) >= min_summary_length
    ]
    
    logger.info(f"Quality filter: {len(articles)} -> {len(filtered)} articles")
    return filtered

def process_articles(articles: List[Dict]) -> List[Dict]:
    logger.info(f"Processing {len(articles)} articles")
    
    articles = deduplicate_articles(articles)
    articles = hype_filter(articles)
    
    logger.info(f"Processing complete: {len(articles)} articles remaining")
    return articles

if __name__ == "__main__":
    test_articles = [
        {
            'title': 'AI Startup Raises $50M',
            'link': 'https://example.com/1',
            'summary': 'A leading AI startup has raised $50 million in Series B funding led by top venture capital firms to expand their operations.',
            'source': 'TechCrunch'
        },
        {
            'title': 'Startup Secures $50M in Funding',
            'link': 'https://example.com/2',
            'summary': 'The same AI company announced today they secured fifty million dollars in their latest funding round backed by major investors.',
            'source': 'VentureBeat'
        },
    ]
    
    processed = process_articles(test_articles)
    print(f"Kept {len(processed)} of {len(test_articles)} articles")
