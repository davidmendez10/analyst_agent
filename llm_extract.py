import os
import json
import re
import time
from typing import List, Dict, Optional
import logging
from groq import Groq
from dotenv import load_dotenv

load_dotenv()

logger = logging.getLogger(__name__)

client = Groq(api_key=os.environ.get("GROQ_API_KEY"))

CATEGORIES = {
    'robotics': ['robot', 'robotics', 'autonomous', 'automation', 'manufacturing'],
    'health_ai': ['health', 'medical', 'healthcare', 'diagnosis', 'patient', 'clinical'],
    'defense_ai': ['defense', 'military', 'warfare', 'security', 'surveillance'],
    'ai_music': ['music', 'audio', 'sound', 'voice', 'speech'],
    'cloud_infra': ['cloud', 'infrastructure', 'server', 'compute', 'platform'],
    'enterprise': ['enterprise', 'business', 'corporate', 'b2b', 'saas'],
    'consumer': ['consumer', 'b2c', 'app', 'mobile', 'user'],
    'fintech': ['finance', 'banking', 'payment', 'trading', 'investment'],
    'edtech': ['education', 'learning', 'training', 'student', 'course'],
    'data_analytics': ['data', 'analytics', 'insight', 'visualization', 'intelligence'],
    'nlp': ['language', 'text', 'nlp', 'chat', 'conversation', 'llm'],
    'computer_vision': ['vision', 'image', 'video', 'visual', 'recognition'],
    'general_ai': ['ai', 'artificial intelligence', 'machine learning', 'ml', 'model']
}

POSITIVE_KEYWORDS = ['success', 'growth', 'innovation', 'breakthrough', 'leading', 'best']
NEGATIVE_KEYWORDS = ['concern', 'issue', 'problem', 'controversy', 'criticism', 'failure']

def guess_category(text: str) -> str:
    text_lower = text.lower()
    
    scores = {}
    for category, keywords in CATEGORIES.items():
        score = sum(1 for kw in keywords if kw in text_lower)
        if score > 0:
            scores[category] = score
    
    if scores:
        return max(scores, key=scores.get)
    return 'general_ai'

def simple_sentiment(text: str) -> float:
    text_lower = text.lower()
    
    positive_count = sum(1 for kw in POSITIVE_KEYWORDS if kw in text_lower)
    negative_count = sum(1 for kw in NEGATIVE_KEYWORDS if kw in text_lower)
    
    if positive_count == 0 and negative_count == 0:
        return 0.0
    
    total = positive_count + negative_count
    return (positive_count - negative_count) / total if total > 0 else 0.0

def extract_json_object(text: str) -> Optional[Dict]:
    if not text:
        return None
    
    text = re.sub(r'```json\s*', '', text)
    text = re.sub(r'```\s*', '', text)
    text = text.strip()
    
    try:
        result = json.loads(text)
        if isinstance(result, list) and len(result) > 0:
            return result[0]
        if isinstance(result, dict):
            return result
    except json.JSONDecodeError:
        pass
    
    json_pattern = r'\{[^{}]*(?:\{[^{}]*\}[^{}]*)*\}'
    matches = re.findall(json_pattern, text, re.DOTALL)
    
    for match in matches:
        try:
            obj = json.loads(match)
            if isinstance(obj, dict):
                return obj
        except json.JSONDecodeError:
            continue
    
    logger.warning(f"Failed to extract JSON from: {text[:200]}")
    return None

def call_llm(prompt: str, max_retries: int = 3) -> Optional[str]:
    for attempt in range(max_retries):
        try:
            chat_completion = client.chat.completions.create(
                messages=[
                    {
                        "role": "system",
                        "content": "You are a helpful assistant that extracts structured information from news articles. Always respond with valid JSON only, no additional text."
                    },
                    {
                        "role": "user",
                        "content": prompt
                    }
                ],
                model="llama-3.1-8b-instant",
                temperature=0.1,
                max_tokens=500
            )
            
            return chat_completion.choices[0].message.content
            
        except Exception as e:
            wait_time = 2 ** attempt
            logger.warning(f"LLM call failed (attempt {attempt + 1}/{max_retries}): {e}")
            
            if attempt < max_retries - 1:
                logger.info(f"Retrying in {wait_time} seconds...")
                time.sleep(wait_time)
            else:
                logger.error(f"All retry attempts failed")
                return None
    
    return None

def extract_with_llm(article: Dict) -> Dict:
    title = article.get('title', '')
    summary = article.get('summary', '')
    
    baseline_category = guess_category(f"{title} {summary}")
    baseline_sentiment = simple_sentiment(f"{title} {summary}")
    
    prompt = f"""Extract the following information from this AI startup news article:

Title: {title}
Summary: {summary}

Return ONLY a JSON object with these fields:
- company_name: The name of the AI startup mentioned (or "Unknown" if not clear)
- category: One of [robotics, health_ai, defense_ai, ai_music, cloud_infra, enterprise, consumer, fintech, edtech, data_analytics, nlp, computer_vision, general_ai]
- sentiment_score: A number from -1 (very negative) to 1 (very positive) based on article tone
- is_funding_news: true if article discusses funding/investment, false otherwise

Example output:
{{"company_name": "Anthropic", "category": "nlp", "sentiment_score": 0.8, "is_funding_news": true}}

Return ONLY the JSON object, no explanations."""

    response = call_llm(prompt)
    
    if response:
        extracted = extract_json_object(response)
        if extracted:
            return {
                'company_name': extracted.get('company_name', 'Unknown'),
                'category': extracted.get('category', baseline_category),
                'sentiment_score': extracted.get('sentiment_score', baseline_sentiment),
                'is_funding_news': extracted.get('is_funding_news', False)
            }
    
    logger.info(f"Using heuristic fallback for: {title[:50]}...")
    return {
        'company_name': 'Unknown',
        'category': baseline_category,
        'sentiment_score': baseline_sentiment,
        'is_funding_news': any(kw in f"{title} {summary}".lower() 
                               for kw in ['funding', 'raises', 'investment', 'series'])
    }

def process_articles_with_llm(articles: List[Dict], batch_delay: float = 0.5) -> List[Dict]:
    logger.info(f"Processing {len(articles)} articles with LLM")
    
    enriched_articles = []
    for i, article in enumerate(articles, 1):
        logger.info(f"Processing article {i}/{len(articles)}: {article.get('title', '')[:50]}...")
        
        extracted = extract_with_llm(article)
        enriched = {**article, **extracted}
        enriched_articles.append(enriched)
        
        if i < len(articles):
            time.sleep(batch_delay)
    
    logger.info(f"LLM processing complete: {len(enriched_articles)} articles enriched")
    return enriched_articles

if __name__ == "__main__":
    test_article = {
        'title': 'Anthropic Raises $500M in Series C Funding',
        'summary': 'AI safety startup Anthropic announced today it has raised $500 million in Series C funding led by major venture capital firms to advance development of its Claude AI assistant.',
        'link': 'https://example.com/test',
        'source': 'TechCrunch'
    }
    
    result = extract_with_llm(test_article)
    print(json.dumps(result, indent=2))
