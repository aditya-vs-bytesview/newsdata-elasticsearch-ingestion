"""
Utility functions for the news pipeline
"""

import hashlib
import logging
from typing import Dict, List
from datetime import datetime

logger = logging.getLogger(__name__)


def generate_article_id(article: Dict) -> str:
    """
    Generate a unique ID for an article based on its URL or content
    
    Args:
        article: Article dictionary
        
    Returns:
        Unique article ID (hash)
    """
    # Prefer using the article link as unique identifier
    if article.get('link'):
        url = article['link']
        return hashlib.md5(url.encode('utf-8')).hexdigest()
    
    # Fallback: use title + pubDate
    identifier = f"{article.get('title', '')}_{article.get('pubDate', '')}"
    return hashlib.md5(identifier.encode('utf-8')).hexdigest()


def deduplicate_articles(articles: List[Dict]) -> List[Dict]:
    """
    Remove duplicate articles based on their generated IDs
    
    Args:
        articles: List of article dictionaries
        
    Returns:
        Deduplicated list of articles
    """
    seen_ids = set()
    unique_articles = []
    
    for article in articles:
        article_id = generate_article_id(article)
        
        if article_id not in seen_ids:
            seen_ids.add(article_id)
            unique_articles.append(article)
    
    duplicates_removed = len(articles) - len(unique_articles)
    if duplicates_removed > 0:
        logger.info(f"Removed {duplicates_removed} duplicate articles")
    
    return unique_articles


def format_datetime(dt_string: str) -> str:
    """
    Format datetime string to ISO format
    
    Args:
        dt_string: Datetime string
        
    Returns:
        ISO formatted datetime string
    """
    try:
        # newsdata.io returns dates in format: "2024-02-10 12:34:56"
        dt = datetime.fromisoformat(dt_string.replace(' ', 'T'))
        return dt.isoformat()
    except Exception as e:
        logger.error(f"Error formatting datetime: {str(e)}")
        return dt_string


def truncate_text(text: str, max_length: int = 500) -> str:
    """
    Truncate text to specified length
    
    Args:
        text: Text to truncate
        max_length: Maximum length
        
    Returns:
        Truncated text
    """
    if not text:
        return ""
    
    if len(text) <= max_length:
        return text
    
    return text[:max_length] + "..."


def clean_article_data(article: Dict) -> Dict:
    """
    Clean and validate article data
    
    Args:
        article: Article dictionary
        
    Returns:
        Cleaned article dictionary
    """
    cleaned = article.copy()
    
    # Remove None values
    cleaned = {k: v for k, v in cleaned.items() if v is not None}
    
    # Ensure arrays are lists
    for field in ['country', 'category', 'keywords', 'creator']:
        if field in cleaned and not isinstance(cleaned[field], list):
            cleaned[field] = [cleaned[field]] if cleaned[field] else []
    
    # Ensure required fields exist
    if 'title' not in cleaned or not cleaned['title']:
        cleaned['title'] = 'Untitled'
    
    return cleaned


def get_stats_summary(articles: List[Dict]) -> Dict:
    """
    Get statistics summary for articles
    
    Args:
        articles: List of articles
        
    Returns:
        Dictionary with statistics
    """
    if not articles:
        return {
            'total': 0,
            'sources': [],
            'categories': [],
            'countries': []
        }
    
    sources = set()
    categories = set()
    countries = set()
    
    for article in articles:
        if article.get('source_id'):
            sources.add(article['source_id'])
        
        if article.get('category'):
            cats = article['category'] if isinstance(article['category'], list) else [article['category']]
            categories.update(cats)
        
        if article.get('country'):
            ctrs = article['country'] if isinstance(article['country'], list) else [article['country']]
            countries.update(ctrs)
    
    return {
        'total': len(articles),
        'sources': list(sources),
        'categories': list(categories),
        'countries': list(countries),
        'source_count': len(sources),
        'category_count': len(categories),
        'country_count': len(countries)
    }


def print_article_summary(article: Dict) -> None:
    """
    Print a formatted summary of an article
    
    Args:
        article: Article dictionary
    """
    print("-" * 80)
    print(f"Title: {article.get('title', 'N/A')}")
    print(f"Source: {article.get('source_id', 'N/A')}")
    print(f"Published: {article.get('pubDate', 'N/A')}")
    print(f"Category: {article.get('category', 'N/A')}")
    print(f"Sentiment: {article.get('sentiment', 'N/A')} ({article.get('sentiment_score', 0.0)})")
    print(f"Link: {article.get('link', 'N/A')}")
    if article.get('description'):
        print(f"Description: {truncate_text(article['description'], 200)}")
    print("-" * 80)


if __name__ == "__main__":
    # Test utility functions
    test_article = {
        'title': 'Test Article',
        'link': 'https://example.com/article',
        'pubDate': '2024-02-10 12:00:00',
        'category': ['technology'],
        'country': ['us']
    }
    
    article_id = generate_article_id(test_article)
    print(f"Generated ID: {article_id}")
    
    stats = get_stats_summary([test_article])
    print(f"\nStats: {stats}")
    
    print_article_summary(test_article)
