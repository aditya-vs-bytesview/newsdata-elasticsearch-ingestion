"""
Sentiment handling module for news articles
Uses newsdata.io's sentiment data (available in paid plans only)
"""

import logging
from typing import Dict, List

logger = logging.getLogger(__name__)


def process_newsdata_sentiment(article: Dict) -> Dict:
    """
    Process sentiment data from newsdata.io API
    
    For FREE plan:
    - 'sentiment' field will be missing or contain "Unlock news sentiment with our Advance Plan"
    
    For PAID plan:
    - 'sentiment' field contains actual sentiment: "positive", "negative", "neutral"
    - 'sentiment_stats' field may contain detailed scores
    
    Args:
        article: Article dictionary from newsdata.io
        
    Returns:
        Dictionary with processed sentiment fields
    """
    sentiment_data = {}
    
    # Check if sentiment exists and is valid
    api_sentiment = article.get('sentiment')
    
    if api_sentiment and isinstance(api_sentiment, str):
        # Check if it's the "upgrade plan" message
        if "Advance Plan" in api_sentiment or "upgrade" in api_sentiment.lower():
            # Free plan - no sentiment available
            sentiment_data['sentiment'] = None
            sentiment_data['sentiment_available'] = False
            logger.debug("Sentiment not available (free plan)")
        else:
            # Paid plan - actual sentiment
            sentiment_data['sentiment'] = api_sentiment.lower()  # normalize to lowercase
            sentiment_data['sentiment_available'] = True
            logger.debug(f"Sentiment available: {api_sentiment}")
    else:
        # No sentiment field at all
        sentiment_data['sentiment'] = None
        sentiment_data['sentiment_available'] = False
    
    # Process sentiment_stats if available (paid plan)
    sentiment_stats = article.get('sentiment_stats')
    if sentiment_stats and isinstance(sentiment_stats, dict):
        sentiment_data['sentiment_stats'] = sentiment_stats
        sentiment_data['sentiment_score'] = sentiment_stats.get('score', 0.0)
    else:
        sentiment_data['sentiment_stats'] = None
        sentiment_data['sentiment_score'] = None
    
    return sentiment_data


def batch_process_sentiment(articles: List[Dict]) -> List[Dict]:
    """
    Process sentiment for multiple articles
    
    Args:
        articles: List of article dictionaries from newsdata.io
        
    Returns:
        List of articles with processed sentiment fields
    """
    logger.info(f"Processing sentiment for {len(articles)} articles")
    
    articles_with_sentiment = 0
    articles_without_sentiment = 0
    
    for article in articles:
        sentiment_data = process_newsdata_sentiment(article)
        article.update(sentiment_data)
        
        # Count sentiment availability
        if sentiment_data.get('sentiment_available'):
            articles_with_sentiment += 1
        else:
            articles_without_sentiment += 1
    
    logger.info(f"Sentiment processing complete:")
    logger.info(f"  - With sentiment: {articles_with_sentiment}")
    logger.info(f"  - Without sentiment: {articles_without_sentiment}")
    
    return articles


def get_sentiment_summary(articles: List[Dict]) -> Dict:
    """
    Get summary of sentiment distribution
    
    Args:
        articles: List of articles with sentiment data
        
    Returns:
        Dictionary with sentiment statistics
    """
    if not articles:
        return {
            'total': 0,
            'with_sentiment': 0,
            'without_sentiment': 0,
            'positive': 0,
            'negative': 0,
            'neutral': 0
        }
    
    total = len(articles)
    with_sentiment = 0
    positive = 0
    negative = 0
    neutral = 0
    
    for article in articles:
        if article.get('sentiment_available'):
            with_sentiment += 1
            sentiment = article.get('sentiment', '').lower()
            
            if sentiment == 'positive':
                positive += 1
            elif sentiment == 'negative':
                negative += 1
            elif sentiment == 'neutral':
                neutral += 1
    
    return {
        'total': total,
        'with_sentiment': with_sentiment,
        'without_sentiment': total - with_sentiment,
        'positive': positive,
        'negative': negative,
        'neutral': neutral,
        'sentiment_percentage': round((with_sentiment / total * 100), 2) if total > 0 else 0
    }


if __name__ == "__main__":
    # Test with sample data
    test_articles = [
        # Paid plan - has sentiment
        {
            'title': 'Great news!',
            'sentiment': 'positive',
            'sentiment_stats': {'score': 0.8}
        },
        # Free plan - upgrade message
        {
            'title': 'Breaking news',
            'sentiment': 'Unlock news sentiment with our Advance Plan'
        },
        # No sentiment field
        {
            'title': 'Another article',
        }
    ]
    
    processed = batch_process_sentiment(test_articles)
    
    print("\nProcessed articles:")
    for i, article in enumerate(processed, 1):
        print(f"{i}. {article['title']}")
        print(f"   Sentiment: {article.get('sentiment', 'N/A')}")
        print(f"   Available: {article.get('sentiment_available', False)}")
        print()
    
    summary = get_sentiment_summary(processed)
    print(f"Summary: {summary}")